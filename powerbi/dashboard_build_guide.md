# Power BI dashboard build guide

## Import
1. Get Data > Text/CSV: import `data/processed/hospital_admissions_clean.csv`.
2. Import `data/processed/daily_bed_occupancy.csv`.
3. Create a Departments table with one row per department and its bed capacity (the six values in the data dictionary).
4. Create a Calendar table: `Calendar = CALENDAR(DATE(2024,1,1), DATE(2026,1,2))`.
5. Mark Calendar as the date table. Relate Calendar[Date] to Admissions[admission_date]. Keep the daily occupancy table related to Calendar[Date] and Departments[department].

## Suggested report pages
- **Executive Overview:** Total Admissions, Currently Admitted, Average LOS, Occupancy % cards; monthly admission trend; occupancy by department.
- **Department Analysis:** department comparison, admission type, age distribution, LOS by department.
- **Bed Utilization:** daily occupancy trend, peak-load days table, department occupancy heatmap.

## Slicers and interactions
- Department
- Calendar month/year
- Admission type
- Drill-through from department to admission detail.

## Visual design
Use a restrained navy/teal/white healthcare palette, consistent typography, descriptive titles, data labels only where useful, and a footer stating: “Synthetic educational dataset — not for clinical or operational decisions.”

> **Deliverable Note:** This folder provides Power BI-ready CSV datasets (`data/processed/`), DAX measures (`measures.dax`), and step-by-step modeling instructions so you do not need to install Power BI Desktop unless desired. No `.pbix` binary file is bundled.
