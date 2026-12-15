import pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/hospital_admissions_raw.csv"
OUT = ROOT / "data/processed/hospital_admissions_clean.csv"
REPORT = ROOT / "reports/data_quality_report.csv"
OVERLAP_REPORT = ROOT / "reports/potential_overlapping_stays.csv"

CAPACITY = {
    "Cardiology": 32,
    "Neurology": 26,
    "Orthopedics": 40,
    "General Medicine": 55,
    "Pediatrics": 28,
    "Oncology": 24,
}


def main() -> None:
    df = pd.read_csv(RAW)
    raw_count = len(df)

    # Standardize text fields
    df["department"] = df["department"].astype(str).str.strip().str.title()
    df["ward"] = df["ward"].astype(str).str.strip().str.title()
    for col in ["admission_type", "gender", "status"]:
        df[col] = df[col].astype(str).str.strip().str.title()

    # Parse dates safely
    df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")
    df["discharge_date"] = pd.to_datetime(df["discharge_date"], errors="coerce")

    # Remove duplicate admission IDs
    duplicate_count = int(df.duplicated(subset=["admission_id"]).sum())
    df = df.drop_duplicates(subset=["admission_id"], keep="first").copy()

    # Validate age (0-120)
    invalid_age = int((~df["age"].between(0, 120)).sum())
    df.loc[~df["age"].between(0, 120), "age"] = pd.NA

    # Validate bed capacity (>0)
    invalid_beds = int((df["bed_capacity"] <= 0).sum())
    df.loc[df["bed_capacity"] <= 0, "bed_capacity"] = df["department"].map(CAPACITY)
    df["bed_capacity"] = df["bed_capacity"].astype(int)

    # Exclude rows with missing/invalid admission dates
    invalid_admission_dates = int(df["admission_date"].isna().sum())
    df = df.dropna(subset=["admission_date"]).copy()

    # Flag invalid discharge dates earlier than admission_date
    negative_los_count = int((df["discharge_date"] < df["admission_date"]).sum())
    df.loc[df["discharge_date"] < df["admission_date"], "discharge_date"] = pd.NaT

    # Synchronize status with discharge_date
    status_mismatch_count = int(
        ((df["discharge_date"].isna()) & (df["status"] != "Admitted")).sum()
        + ((df["discharge_date"].notna()) & (df["status"] != "Discharged")).sum()
    )
    df["status"] = df["discharge_date"].apply(lambda d: "Admitted" if pd.isna(d) else "Discharged")

    # Derived metrics and calendar dimensions
    df["length_of_stay_days"] = (df["discharge_date"] - df["admission_date"]).dt.days
    df["is_same_day_discharge"] = df["length_of_stay_days"].eq(0)
    df["is_currently_admitted"] = df["discharge_date"].isna()
    df["admission_month"] = df["admission_date"].dt.to_period("M").astype(str)
    df["admission_year"] = df["admission_date"].dt.year

    # Detect potential overlapping stays for the same patient
    overlaps = []
    far_future = pd.Timestamp("2099-12-31")
    for pid, grp in df.groupby("patient_id"):
        if len(grp) < 2:
            continue
        rows = grp.sort_values(["admission_date", "admission_id"]).to_dict("records")
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                r1, r2 = rows[i], rows[j]
                end1 = far_future if pd.isna(r1["discharge_date"]) else r1["discharge_date"]
                end2 = far_future if pd.isna(r2["discharge_date"]) else r2["discharge_date"]
                if r1["admission_date"] < end2 and r2["admission_date"] < end1:
                    overlaps.append({
                        "patient_id": pid,
                        "admission_id_1": r1["admission_id"],
                        "admission_id_2": r2["admission_id"],
                        "start_1": r1["admission_date"].strftime("%Y-%m-%d"),
                        "end_1": "" if pd.isna(r1["discharge_date"]) else r1["discharge_date"].strftime("%Y-%m-%d"),
                        "start_2": r2["admission_date"].strftime("%Y-%m-%d"),
                        "end_2": "" if pd.isna(r2["discharge_date"]) else r2["discharge_date"].strftime("%Y-%m-%d"),
                    })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.parent.mkdir(parents=True, exist_ok=True)

    df.to_csv(OUT, index=False, date_format="%Y-%m-%d")
    pd.DataFrame(overlaps).to_csv(OVERLAP_REPORT, index=False)

    checks = [
        ["Raw rows", raw_count, "Source row count"],
        ["Duplicate admission IDs removed", duplicate_count, "Keep first admission_id"],
        ["Invalid age values", invalid_age, "Set to null; valid range 0-120"],
        ["Invalid bed capacity values", invalid_beds, "Replace using department capacity lookup"],
        ["Invalid admission dates", invalid_admission_dates, "Exclude rows without valid admission date"],
        ["Discharge before admission", negative_los_count, "Set invalid discharge_date to null"],
        ["Status-discharge mismatches fixed", status_mismatch_count, "Aligned status with discharge_date presence"],
        ["Missing discharge dates", int(df["discharge_date"].isna().sum()), "Retain as currently admitted"],
        ["Same-day discharges", int(df["is_same_day_discharge"].sum()), "LOS = 0 days"],
        ["Potential overlapping stay pairs", len(overlaps), "Logged to reports/potential_overlapping_stays.csv"],
        ["Clean rows", len(df), "Rows after cleaning"],
    ]
    pd.DataFrame(checks, columns=["Check", "Count", "Action"]).to_csv(REPORT, index=False)
    print(f"Cleaned {len(df)} rows -> {OUT}")
    print(f"Quality report -> {REPORT} | Overlap pairs -> {len(overlaps)}")


if __name__ == "__main__":
    main()
