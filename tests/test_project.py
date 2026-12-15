import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN_CSV = ROOT / "data/processed/hospital_admissions_clean.csv"
OCC_CSV = ROOT / "data/processed/daily_bed_occupancy.csv"
MANUAL_CSV = ROOT / "tests/los_manual_validation_20.csv"


class TestHospitalPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.df = pd.read_csv(CLEAN_CSV, parse_dates=["admission_date", "discharge_date"])
        cls.occ = pd.read_csv(OCC_CSV, parse_dates=["census_date"])
        cls.manual = pd.read_csv(MANUAL_CSV)

    def test_unique_admission_ids(self):
        self.assertTrue(self.df["admission_id"].is_unique, "Duplicate admission_id found")

    def test_nonnegative_length_of_stay(self):
        los = self.df["length_of_stay_days"].dropna()
        self.assertTrue((los >= 0).all(), "Negative length of stay found")

    def test_same_day_discharge_is_zero(self):
        same_day = self.df[self.df["is_same_day_discharge"] == True]
        self.assertGreaterEqual(len(same_day), 1)
        self.assertTrue((same_day["length_of_stay_days"] == 0).all())

    def test_missing_discharge_retained_as_open(self):
        open_cases = self.df[self.df["discharge_date"].isna()]
        self.assertEqual(len(open_cases), 47)
        self.assertTrue(open_cases["is_currently_admitted"].all())
        self.assertTrue((open_cases["status"] == "Admitted").all())

    def test_discharged_status_consistency(self):
        closed_cases = self.df[self.df["discharge_date"].notna()]
        self.assertEqual(len(closed_cases), 553)
        self.assertTrue((closed_cases["status"] == "Discharged").all())

    def test_valid_bed_capacity(self):
        self.assertTrue((self.df["bed_capacity"] > 0).all())

    def test_manual_20_los_validation(self):
        merged = pd.merge(
            self.manual,
            self.df[["admission_id", "length_of_stay_days"]],
            on="admission_id",
            how="inner",
        )
        self.assertEqual(len(merged), 20)
        self.assertTrue((merged["manual_los_days"] == merged["length_of_stay_days"]).all())

    def test_daily_occupancy_integrity(self):
        self.assertFalse(self.occ.empty)
        self.assertTrue((self.occ["occupied_beds"] >= 0).all())
        self.assertTrue((self.occ["occupancy_pct"] >= 0).all())
        self.assertTrue((self.occ["occupancy_pct"] <= 100).all())
        self.assertEqual(self.occ["census_date"].min().strftime("%Y-%m-%d"), "2024-01-02")
        self.assertEqual(self.occ["census_date"].max().strftime("%Y-%m-%d"), "2026-01-02")


if __name__ == "__main__":
    unittest.main(verbosity=2)
