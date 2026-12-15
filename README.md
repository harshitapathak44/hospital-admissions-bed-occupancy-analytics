# Hospital Admissions & Bed Occupancy Analytics System
**HCL Data Analytics Project (Project #14) | Python + Oracle Live SQL + Streamlit + Plotly + Power BI-Ready**

> **Live Dashboard:** https://hospital-admissions-bed-occupancy-analytics-fdnd37euhjcwyapphx.streamlit.app/ 
> **Demo Video:** https://drive.google.com/file/d/1vlH1-5qD7aWksKc00LGJSfi8a2R6JTy4/view?usp=drive_link  

> **Dataset Notice:** All records in this repository are synthetic and created strictly for academic demonstration. They do not represent real patients and must not be used for clinical or operational decisions.

## Project Overview
An end-to-end, lightweight healthcare data analytics pipeline that cleans raw hospital admission records, validates data quality, models relational tables in Oracle Live SQL, computes midnight-census bed utilization, and serves an interactive **Streamlit + Plotly** dashboard alongside **Power BI-ready** CSVs and DAX measures.

## Repository Structure
```text
Hospital_Admissions_Bed_Occupancy_Final/
├── app/
│   └── streamlit_app.py                 # Interactive Streamlit + Plotly dashboard
├── data/
│   ├── raw/
│   │   └── hospital_admissions_raw.csv  # Raw input dataset (601 rows with deliberate anomalies)
│   └── processed/
│       ├── hospital_admissions_clean.csv# Validated dataset (600 rows)
│       └── daily_bed_occupancy.csv      # Midnight-census daily occupancy (4,392 dept-days)
├── docs/
│   ├── data_dictionary.md               # Field definitions & occupancy rules
│   └── er_diagram.md                    # Mermaid ER diagram (DEPARTMENTS & ADMISSIONS)
├── excel/
│   ├── Hospital_Admissions_Analysis.xlsx
│   └── Power_Query_and_Pivot_Instructions.md
├── powerbi/
│   ├── dashboard_build_guide.md         # Step-by-step Power BI Desktop build guide
│   └── measures.dax                     # Ready-to-use DAX KPI & midnight-census measures
├── reports/
│   ├── data_quality_report.csv          # Automated cleaning audit log
│   ├── potential_overlapping_stays.csv  # Patient-level overlap audit log
│   ├── insights_summary.md              # Verified analytical findings
│   └── project_report.md                # Complete academic project report
├── sql/
│   ├── 01_schema.sql                    # Oracle DDL, constraints & indexes
│   ├── 02_seed_departments.sql          # Department capacity seed script
│   ├── 02b_seed_admissions_livesql.sql  # Oracle Live SQL direct INSERT ALL load (600 rows)
│   ├── 03_queries.sql                   # 8 analytical SQL queries
│   ├── 04_staging_and_load.sql          # Optional staging table for SQL*Loader
│   └── 04_sqlldr.ctl                    # Optional SQL*Loader control file
├── src/
│   ├── clean_data.py                    # Data cleaning, validation & overlap detection
│   └── analyze.py                       # Descriptive analytics & daily occupancy engine
├── tests/
│   ├── los_manual_validation_20.csv     # 20-record hand-verified LOS benchmark
│   └── test_project.py                  # Automated unit & data-integrity test suite
├── .gitignore
├── requirements.txt
└── README.md
```

## Quick Start on Windows (Lightweight — Uses Existing Environment)
No database server, Docker, or heavy BI software is required.

1. **Open Command Prompt or PowerShell** inside the project folder and install only missing Python packages (if not already installed):
   ```cmd
   pip install -r requirements.txt
   ```
2. **Run Data Cleaning & Analytics Pipeline:**
   ```cmd
   python src/clean_data.py
   python src/analyze.py
   ```
3. **Run Automated Verification Tests:**
   ```cmd
   python -m unittest discover -s tests -v
   ```
4. **Launch the Interactive Dashboard:**
   ```cmd
   streamlit run app/streamlit_app.py
   ```

## Oracle Live SQL Execution Guide (Zero Local Installation)
1. Open [Oracle Live SQL](https://livesql.oracle.com/) in your browser and sign in.
2. Run `sql/01_schema.sql` to create `DEPARTMENTS`, `ADMISSIONS`, constraints, and indexes.
3. Run `sql/02_seed_departments.sql` to insert the 6 departments (205 total beds).
4. Run `sql/02b_seed_admissions_livesql.sql` to load all 600 cleaned admissions directly in the browser.
5. Run `sql/03_queries.sql` to execute all 8 analytical queries (KPIs, department ALOS, monthly trends, open stays, midnight census, top 10 peak days, overlapping stays, and same-day discharges).

## Key Verified Findings
* **Total Valid Admissions:** 600 (553 discharged, 47 currently admitted, 1 same-day discharge)
* **Average Completed Length of Stay:** 4.18 days (highest in General Medicine at 4.51 days)
* **Peak Admission Month:** May 2024 (`2024-05`) with 35 admissions
* **Hospital-Wide Peak Occupancy:** 25.37% (52/205 beds) on `2025-11-01`
* **Department Peak Occupancy:** Neurology reached 38.46% (10/26 beds) on `2025-11-27` and `2025-11-28`

## Power BI & Excel Deliverables
* **Power BI:** Import `data/processed/hospital_admissions_clean.csv` and `data/processed/daily_bed_occupancy.csv` into Power BI Desktop using `powerbi/dashboard_build_guide.md` and `powerbi/measures.dax`. *(Note: Power BI-ready datasets and DAX code are provided so Power BI Desktop installation is optional; no `.pbix` file is included).*
* **Excel:** Open `excel/Hospital_Admissions_Analysis.xlsx` and follow `excel/Power_Query_and_Pivot_Instructions.md`.
## Author
**Harshita Pathak**

B.Tech Computer Science & Engineering | HCL Data Analytics Project
