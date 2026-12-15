# Excel / Power Query route
1. Data > Get Data > From Text/CSV > select `hospital_admissions_raw.csv` > Transform Data.
2. In Power Query: promote headers; set admission_date and discharge_date to Date; trim/clean text columns; standardize department and admission_type; remove duplicate admission_id; replace invalid bed_capacity using department lookup; filter invalid admission_date; retain null discharge_date as currently admitted.
3. Add custom column `LengthOfStayDays`: if discharge_date is null then null else Duration.Days(discharge_date-admission_date). Same-day discharge is 0.
4. Close & Load to a table. The supplied workbook contains ready-to-review cleaned data and summary sheets; the instructions describe how to reproduce the transformations in Power Query.
5. Create actual PivotTables from Cleaned_Admissions: admissions by department; average LOS by department; admissions by month; currently admitted by department.
6. Insert slicers for department, admission_type, and admission_year. Add a timeline for admission_date.
7. Build a dashboard sheet with KPI cells, monthly trend, department bar chart, and daily occupancy line chart. Connect each slicer to all relevant PivotTables using Report Connections.

Note: The provided workbook contains analysis tables and data, not native Excel PivotTable objects or slicers; create those through the Excel UI using the steps above.
