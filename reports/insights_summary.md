# Analytical Insights Summary — Hospital Admissions & Bed Occupancy

> **Dataset Notice:** All metrics below are computed directly from the cleaned synthetic dataset (`data/processed/hospital_admissions_clean.csv`, 600 valid admissions across 2024–2025) for academic demonstration.

## 1. Key Operational KPIs
* **Total Valid Admissions:** 600 (321 in 2024; 279 in 2025)
* **Discharged Admissions:** 553 (92.17%)
* **Currently Admitted (Open Stays):** 47 (7.83%)
* **Same-Day Discharges (LOS = 0 Days):** 1 (`ADM0006`, Oncology, 2024-12-13)
* **Overall Average Completed Length of Stay (ALOS):** 4.18 days (Median: 3.00 days)
* **Total Configured Hospital Bed Capacity:** 205 beds across 6 departments

## 2. Department-Wise Admissions & Length of Stay
| Department | Ward | Bed Capacity | Total Admissions | Discharged | Currently Admitted | Avg Completed LOS (Days) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **General Medicine** | Medical Ward | 55 | 142 | 134 | 8 | **4.51** |
| **Orthopedics** | Ortho Ward | 40 | 115 | 106 | 9 | 4.17 |
| **Cardiology** | Cardiac Ward | 32 | 112 | 102 | 10 | 4.05 |
| **Neurology** | Neuro Ward | 26 | 92 | 85 | 7 | 4.11 |
| **Oncology** | Oncology Ward | 24 | 75 | 68 | 7 | 4.13 |
| **Pediatrics** | Children Ward | 28 | 64 | 58 | 6 | 3.79 |

* **Highest Admission Volume:** **General Medicine** (142 admissions; 23.67% of all admissions).
* **Highest Average Completed LOS:** **General Medicine** (4.51 days), followed by **Orthopedics** (4.17 days).
* **Highest Current Inpatient Load:** **Cardiology** (10 currently admitted patients).

## 3. Monthly & Seasonal Admission Trends
* **Peak Admission Month:** **May 2024 (`2024-05`)** recorded the highest monthly volume with **35 admissions**.
* **Annual Comparison:** Admission volume decreased by 13.08% from **321 admissions in 2024** to **279 admissions in 2025**, while average completed length of stay remained stable (4.17 days vs. 4.18 days).

## 4. Bed Occupancy & Peak-Load Analysis (Midnight Census)
* **Highest Department Peak Occupancy %:** **Neurology** reached **38.46%** (10 of 26 beds occupied) on **2025-11-27** and **2025-11-28**, followed closely by **Cardiology** at **37.50%** (12 of 32 beds occupied) from **2025-10-31 to 2025-11-02**.
* **Top 10 Hospital-Wide Peak-Load Dates (out of 205 total beds):**
  1. **2025-11-01:** 52 beds occupied (**25.37%**)
  2. **2025-10-31:** 51 beds occupied (**24.88%**)
  3. **2025-12-30:** 51 beds occupied (**24.88%**)
  4. **2025-12-31:** 51 beds occupied (**24.88%**)
  5. **2025-11-02:** 50 beds occupied (**24.39%**)
  6. **2025-12-01:** 50 beds occupied (**24.39%**)
  7. **2025-12-23:** 50 beds occupied (**24.39%**)
  8. **2025-12-24:** 50 beds occupied (**24.39%**)
  9. **2025-12-25:** 50 beds occupied (**24.39%**)
  10. **2025-12-28:** 50 beds occupied (**24.39%**)

## 5. Data Quality Audit Findings
* **Raw vs. Clean Records:** 601 raw rows cleaned to **600 valid rows**.
* **Issues Resolved:**
  * Removed **1 duplicate `admission_id`** (`ADM0045` duplicate kept first occurrence).
  * Nulled **1 invalid age** outside the `0–120` range (`ADM0025`, age `-5`).
  * Imputed **1 invalid bed capacity** (`ADM0033`, capacity `0` replaced via department capacity lookup).
  * Synchronized **1 status mismatch** (`ADM0014` had missing/invalid `discharge_date` but status `"Discharged"`, updated to `"Admitted"`).
  * Flagged **37 potential overlapping stay pairs** across repeat `patient_id` records in `reports/potential_overlapping_stays.csv` for administrative audit.
