import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLEAN_CSV = ROOT / "data/processed/hospital_admissions_clean.csv"
OCC_CSV = ROOT / "data/processed/daily_bed_occupancy.csv"

CAPACITY = {
    "Cardiology": 32,
    "Neurology": 26,
    "Orthopedics": 40,
    "General Medicine": 55,
    "Pediatrics": 28,
    "Oncology": 24,
}


def main() -> None:
    df = pd.read_csv(CLEAN_CSV, parse_dates=["admission_date", "discharge_date"])
    completed = df[df["discharge_date"].notna()].copy()

    print("=== HOSPITAL ADMISSIONS & BED OCCUPANCY SUMMARY ===")
    print(f"Total Clean Admissions : {len(df)}")
    print(f"Discharged Patients    : {len(completed)}")
    print(f"Currently Admitted     : {int(df['discharge_date'].isna().sum())}")
    print(f"Same-Day Discharges    : {int(df['is_same_day_discharge'].sum())}")
    print(f"Overall Avg LOS (Days) : {completed['length_of_stay_days'].mean():.2f}")
    print(f"Median LOS (Days)      : {completed['length_of_stay_days'].median():.2f}")

    # Department summary
    dept_summary = (
        df.groupby("department", as_index=False)
        .agg(
            total_admissions=("admission_id", "count"),
            discharged=("discharge_date", lambda s: s.notna().sum()),
            currently_admitted=("discharge_date", lambda s: s.isna().sum()),
            avg_los_days=("length_of_stay_days", "mean"),
        )
        .sort_values("total_admissions", ascending=False)
    )
    dept_summary["avg_los_days"] = dept_summary["avg_los_days"].round(2)
    print("\n--- Department Summary ---")
    print(dept_summary.to_string(index=False))

    # Monthly trend
    monthly_summary = (
        df.groupby("admission_month", as_index=False)
        .agg(admissions=("admission_id", "count"))
        .sort_values("admission_month")
    )
    peak_month = monthly_summary.sort_values("admissions", ascending=False).iloc[0]
    print(f"\nPeak Admission Month   : {peak_month['admission_month']} ({peak_month['admissions']} admissions)")

    # Yearly trend
    yearly_summary = (
        df.groupby("admission_year", as_index=False)
        .agg(admissions=("admission_id", "count"), avg_los_days=("length_of_stay_days", "mean"))
    )
    yearly_summary["avg_los_days"] = yearly_summary["avg_los_days"].round(2)
    print("\n--- Yearly Summary ---")
    print(yearly_summary.to_string(index=False))

    # Daily Midnight Census Occupancy (admission_date inclusive, discharge_date exclusive)
    start_date = df["admission_date"].min().normalize()
    end_date = max(df["admission_date"].max(), df["discharge_date"].max()).normalize()

    daily = []
    for day in pd.date_range(start_date, end_date, freq="D"):
        for dept, capacity in CAPACITY.items():
            active = df[
                (df["department"] == dept)
                & (df["admission_date"] <= day)
                & (df["discharge_date"].isna() | (df["discharge_date"] > day))
            ]
            occupied = int(active["admission_id"].nunique())
            available = max(capacity - occupied, 0)
            occ_pct = round(100.0 * occupied / capacity, 2)
            daily.append([day.strftime("%Y-%m-%d"), dept, capacity, occupied, available, occ_pct])

    occ = pd.DataFrame(
        daily,
        columns=["census_date", "department", "bed_capacity", "occupied_beds", "available_beds", "occupancy_pct"],
    )
    occ.to_csv(OCC_CSV, index=False)

    # Overall hospital daily peak occupancy
    hospital_daily = (
        occ.groupby("census_date", as_index=False)
        .agg(occupied_beds=("occupied_beds", "sum"), total_beds=("bed_capacity", "sum"))
    )
    hospital_daily["occupancy_pct"] = (100.0 * hospital_daily["occupied_beds"] / hospital_daily["total_beds"]).round(2)

    print("\n--- Top 10 Hospital-Wide Peak Occupancy Dates ---")
    print(hospital_daily.sort_values(["occupancy_pct", "census_date"], ascending=[False, True]).head(10).to_string(index=False))

    print("\n--- Top 10 Department-Level Peak Occupancy Days ---")
    print(occ.sort_values(["occupancy_pct", "census_date"], ascending=[False, True]).head(10).to_string(index=False))


if __name__ == "__main__":
    main()
