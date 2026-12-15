-- 05_views.sql
-- Analytical Views for Hospital Admissions and Bed Occupancy (Oracle Live SQL Compatible)

-- View 1: Department-Level Admissions and Length-of-Stay KPI Summary
CREATE OR REPLACE VIEW vw_department_kpis AS
SELECT
    d.department_id,
    d.department_name,
    d.ward_name,
    d.bed_capacity,
    COUNT(a.admission_id) AS total_admissions,
    COUNT(a.discharge_date) AS discharged_admissions,
    SUM(CASE WHEN a.discharge_date IS NULL THEN 1 ELSE 0 END) AS currently_admitted,
    SUM(CASE WHEN a.discharge_date = a.admission_date THEN 1 ELSE 0 END) AS same_day_discharges,
    ROUND(AVG(a.discharge_date - a.admission_date), 2) AS avg_completed_los_days
FROM departments d
LEFT JOIN admissions a ON d.department_id = a.department_id
GROUP BY d.department_id, d.department_name, d.ward_name, d.bed_capacity;

-- View 2: Daily Department Bed Occupancy (Midnight Census, Discharge Exclusive)
CREATE OR REPLACE VIEW vw_daily_bed_occupancy AS
WITH bounds AS (
    SELECT MIN(admission_date) AS min_dt,
           GREATEST(MAX(admission_date), MAX(discharge_date)) AS max_dt
    FROM admissions
),
calendar AS (
    SELECT (b.min_dt + LEVEL - 1) AS census_date
    FROM bounds b
    CONNECT BY LEVEL <= (b.max_dt - b.min_dt + 1)
)
SELECT
    c.census_date,
    d.department_id,
    d.department_name,
    d.ward_name,
    d.bed_capacity,
    COUNT(a.admission_id) AS occupied_beds,
    GREATEST(d.bed_capacity - COUNT(a.admission_id), 0) AS available_beds,
    ROUND(100 * COUNT(a.admission_id) / d.bed_capacity, 2) AS occupancy_pct
FROM calendar c
CROSS JOIN departments d
LEFT JOIN admissions a
    ON a.department_id = d.department_id
   AND a.admission_date <= c.census_date
   AND (a.discharge_date IS NULL OR a.discharge_date > c.census_date)
GROUP BY c.census_date, d.department_id, d.department_name, d.ward_name, d.bed_capacity;

-- Verification Queries on Views
SELECT * FROM vw_department_kpis ORDER BY total_admissions DESC;
SELECT * FROM vw_daily_bed_occupancy ORDER BY occupancy_pct DESC, census_date ASC FETCH FIRST 10 ROWS ONLY;
