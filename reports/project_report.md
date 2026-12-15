# Hospital Admissions & Bed Occupancy Analytics System
**Course:** B.Tech 2nd Year — Data Analytics Project (Project #14)  
**Student Name:** [Your Name] | **Roll No:** [Your Roll Number] | **Faculty Mentor:** [Faculty Name]

---

## 1. Abstract
Efficient hospital bed management relies on accurate tracking of patient admissions, discharge turnaround, length of stay (LOS), and daily ward utilization. This project presents an end-to-end, lightweight healthcare analytics system built using **Python (Pandas, Plotly, Streamlit)** and **Oracle Live SQL**, alongside **Power BI-ready** semantic models and DAX measures. Using a reproducible synthetic dataset of 601 hospital admission records (2024–2025), the pipeline performs automated data validation, resolves anomalies, computes midnight-census occupancy across six clinical departments (205 total configured beds), and delivers an interactive dashboard. Across 600 validated admissions, the overall average completed LOS is **4.18 days**, **47 patients** remain currently admitted, and hospital-wide occupancy peaks at **25.37% (52/205 beds)** on **November 1, 2025**.

## 2. Problem Statement
Hospital operations teams frequently struggle with fragmented admission logs, inconsistent date entries, unclosed patient stays, and lack of visibility into ward-level peak loads. Without standardized definitions for same-day discharges, open admissions, and midnight bed census, capacity planning becomes reactive. This project addresses these challenges by constructing a reproducible, auditable analytical workflow that transforms raw admission logs into validated KPIs and interactive visual analytics.

## 3. Objectives
1. **Data Engineering & Quality Assurance:** Clean and standardize raw hospital admissions data, handling duplicate keys, invalid ages, invalid bed capacities, date anomalies, and status mismatches.
2. **Relational Database Design & SQL Analytics:** Design a normalized 3NF Oracle schema with constraints and indexes, and execute analytical SQL queries in **Oracle Live SQL**.
3. **Python Operational Analytics:** Compute department-wise admissions, monthly/yearly trends, average completed LOS, currently admitted patient load, and daily midnight-census occupancy.
4. **Interactive Visualization:** Build a responsive **Streamlit + Plotly** dashboard with multi-dimensional filters, KPI cards, trend charts, and CSV export, plus **Power BI-ready** CSVs and DAX measures.
5. **Verification & Documentation:** Validate 20 manual LOS test cases, run automated unit assertions, and document methodology, ER modeling, and findings.

## 4. Methodology
The system follows a four-stage modular analytics architecture:
1. **Ingestion & Cleaning (`src/clean_data.py`):** Reads `data/raw/hospital_admissions_raw.csv`, enforces data types and domain rules, flags overlapping stays, and outputs `data/processed/hospital_admissions_clean.csv` and `reports/data_quality_report.csv`.
2. **Analytics & Midnight Census Engine (`src/analyze.py`):** Generates `data/processed/daily_bed_occupancy.csv` across every calendar date (`2024-01-02` to `2026-01-02`) and department using strict midnight-census logic (`admission_date <= census_date < discharge_date`).
3. **Relational Database Layer (`sql/`):** Implements `departments` and `admissions` tables in Oracle Live SQL (`01_schema.sql`, `02_seed_departments.sql`, `02b_seed_admissions_livesql.sql`) and runs 8 analytical queries (`03_queries.sql`).
4. **Presentation & BI Layer (`app/streamlit_app.py` & `powerbi/`):** Serves interactive charts and KPIs via Streamlit/Plotly while providing Power BI-compatible datasets, star-schema instructions, and DAX formulas.

## 5. Tools and Technologies
* **Programming & Data Processing:** Python 3.10+, Pandas, NumPy
* **Interactive Dashboarding:** Streamlit, Plotly
* **Database & Querying:** Oracle Live SQL (ANSI/Oracle SQL, CTEs, `CONNECT BY` calendar generation)
* **BI & Spreadsheet Integration:** Power BI-ready CSVs & DAX measures; Microsoft Excel workbook
* **Testing & Version Control:** Python `unittest` / `pytest`, Git & GitHub

## 6. Database Design & ER Diagram
The relational database separates static department capacity metadata (`DEPARTMENTS`) from transactional encounter records (`ADMISSIONS`) in Third Normal Form (3NF).

```mermaid
erDiagram
    DEPARTMENTS ||--o{ ADMISSIONS : contains
    DEPARTMENTS {
        number department_id PK
        varchar department_name UK
        varchar ward_name
        number bed_capacity
    }
    ADMISSIONS {
        varchar admission_id PK
        varchar patient_id
        number department_id FK
        date admission_date
        date discharge_date
        varchar admission_type
        varchar gender
        number age
        varchar status
    }
```

* **Integrity Constraints:** Primary keys on `department_id` and `admission_id`; foreign key `admissions.department_id -> departments.department_id`; `CHECK (bed_capacity > 0)`; `CHECK (discharge_date IS NULL OR discharge_date >= admission_date)`; `CHECK (age IS NULL OR age BETWEEN 0 AND 120)`.
* **Indexes:** `idx_adm_date` on `(admission_date)`, `idx_adm_dept_date` on `(department_id, admission_date)`, and `idx_adm_patient` on `(patient_id)` to accelerate range scans and self-join overlap audits.

## 7. Data Dictionary & KPI Definitions
* **`admission_id` / `patient_id`:** Unique encounter identifier and synthetic patient key.
* **`department` / `ward` / `bed_capacity`:** Clinical unit and configured bed count (General Medicine: 55, Orthopedics: 40, Cardiology: 32, Pediatrics: 28, Neurology: 26, Oncology: 24; Total = 205).
* **`length_of_stay_days`:** `discharge_date - admission_date` for discharged patients. Same-day discharges equal `0` days; open stays (`discharge_date IS NULL`) are excluded from completed ALOS.
* **`occupied_beds` (Midnight Census):** Count of admissions where `admission_date <= census_date` and (`discharge_date IS NULL` or `discharge_date > census_date`). Discharge date is exclusive.
* **`occupancy_pct`:** `(occupied_beds / bed_capacity) * 100`.

## 8. Implementation & Dashboard Explanation
* **Data Cleaning (`src/clean_data.py`):** Standardizes string casing, deduplicates `admission_id`, repairs invalid bed capacities via lookup, aligns `status` with `discharge_date`, and detects potential overlapping stays per patient.
* **Interactive Streamlit App (`app/streamlit_app.py`):**
  * **Sidebar Slicers:** Multi-select filters for *Department*, *Admission/Census Year*, and *Admission Type* with empty-state guards.
  * **Executive KPI Cards:** Total Admissions, Currently Admitted, Avg Completed LOS, Avg Bed Occupancy %, and Peak Occupancy % with peak date.
  * **Interactive Visuals:** Department Admissions & Avg LOS bar chart, Monthly Admission Trend by Admission Type, Daily Midnight-Census Occupied vs. Capacity line chart, and Average vs. Peak Occupancy % grouped bar chart.
  * **Data Explorer & Export:** Searchable admissions table with one-click CSV download, Top 10 Peak-Load Days table, and Data Quality Audit tab.
* **Power BI Deliverables (`powerbi/`):** Provides Power BI-ready processed CSVs, a star-schema setup guide (`powerbi/dashboard_build_guide.md`), and validated DAX measures (`powerbi/measures.dax`). *(Note: A `.pbix` binary file is not included so no local Power BI Desktop installation is required).*

## 9. Results and Insights
1. **General Medicine Drives Volume and Stay Duration:** General Medicine accounts for the highest share of admissions (**142 admissions**, 23.67%) and the longest average completed stay (**4.51 days**), compared to Pediatrics at **3.79 days**.
2. **Concentrated Year-End & Autumn Peak Loads:** All top 10 hospital-wide peak occupancy dates occurred in late October, November, and December 2025, peaking on **2025-11-01** at **25.37% (52/205 beds)**.
3. **Ward-Level Bottlenecks Exceed Hospital Averages:** While overall hospital occupancy stayed below 26%, **Neurology** reached **38.46%** (10/26 beds) on November 27–28, 2025, and **Cardiology** reached **37.50%** (12/32 beds) from October 31 to November 2, 2025, showing why ward-level monitoring is critical even when aggregate capacity appears ample.
4. **Data Hygiene Impact:** Automated cleaning caught 1 duplicate admission, 1 negative age, 1 zero-bed capacity entry, 1 status mismatch, and 37 overlapping patient-stay pairs—preventing silent distortion in downstream SQL and BI aggregations.

## 10. Testing & Quality Assurance
* **20-Record Manual LOS Verification (`tests/los_manual_validation_20.csv`):** Hand-calculated LOS across 20 sample encounters (including same-day discharge `ADM0006` = 0 days and year-boundary stay `ADM0013` = 6 days) achieved **100% match (20/20)** with Python output.
* **Automated Test Suite (`tests/test_project.py`):** 8 automated assertions verify unique IDs, non-negative LOS, zero-day same-day discharge handling, open stay retention (`47` rows), status consistency (`553` discharged), positive bed capacities, manual CSV parity, and daily occupancy bounds (`0–100%`).

## 11. Limitations & Future Scope
* **Synthetic Data:** Records are synthetically generated for educational evaluation and do not reflect clinical acuity or real hospital operations.
* **Census Granularity:** Uses date-level midnight census rather than hourly timestamps, intra-hospital ward transfers, or dynamic staffed-bed fluctuations.
* **Future Scope:** Incorporate timestamp-level ADT (Admission-Discharge-Transfer) event logs, bed-level room tracking, and short-term occupancy forecasting.

## 12. Conclusion
The Hospital Admissions & Bed Occupancy Analytics System successfully demonstrates an end-to-end data analytics lifecycle—from raw data validation and Oracle SQL modeling to interactive visual analytics and automated testing—while maintaining a lightweight, zero-server footprint.

## 13. References
1. ABES Engineering College — B.Tech 2nd Year Data Analyst Project List (Project #14: *Hospital Admissions and Bed Occupancy Dashboard*).
2. Pandas Documentation — Time Series & Date Functionality (`https://pandas.pydata.org/docs/`).
3. Oracle Live SQL Documentation (`https://livesql.oracle.com/`).
4. Streamlit & Plotly Python Graphing Library Documentation (`https://docs.streamlit.io/`, `https://plotly.com/python/`).
