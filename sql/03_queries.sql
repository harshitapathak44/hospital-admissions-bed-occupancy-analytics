-- 03_queries.sql
-- Analytical Queries for Hospital Admissions & Bed Occupancy (Oracle Live SQL Compatible)
-- Metric Conventions:
--   1. LOS = discharge_date - admission_date (Same-day discharge = 0 days; open stays excluded from avg LOS)
--   2. Midnight Census = admission_date <= census_date AND (discharge_date IS NULL OR discharge_date > census_date)

-- Query 1: Overall Hospital KPI Summary
SELECT
    COUNT(*) AS total_admissions,
    COUNT(discharge_date) AS discharged_admissions,
    SUM(CASE WHEN discharge_date IS NULL THEN 1 ELSE 0 END) AS currently_admitted,
    SUM(CASE WHEN discharge_date = admission_date THEN 1 ELSE 0 END) AS same_day_discharges,
    ROUND(AVG(discharge_date - admission_date), 2) AS avg_completed_los_days
FROM admissions;

-- Query 2: Department-Wise Admissions, Active Load & Average Completed Length of Stay
SELECT
    d.department_name,
    d.ward_name,
    d.bed_capacity,
    COUNT(a.admission_id) AS total_admissions,
    COUNT(a.discharge_date) AS discharged_admissions,
    SUM(CASE WHEN a.discharge_date IS NULL THEN 1 ELSE 0 END) AS currently_admitted,
    ROUND(AVG(a.discharge_date - a.admission_date), 2) AS avg_los_days
FROM departments d
LEFT JOIN admissions a ON d.department_id = a.department_id
GROUP BY d.department_name, d.ward_name, d.bed_capacity
ORDER BY total_admissions DESC;

-- Query 3: Monthly Admission Trend Across Departments
SELECT
    TO_CHAR(a.admission_date, 'YYYY-MM') AS admission_month,
    COUNT(*) AS total_admissions,
    SUM(CASE WHEN a.admission_type = 'Emergency' THEN 1 ELSE 0 END) AS emergency_admissions,
    SUM(CASE WHEN a.admission_type = 'Elective' THEN 1 ELSE 0 END) AS elective_admissions,
    SUM(CASE WHEN a.admission_type = 'Referral' THEN 1 ELSE 0 END) AS referral_admissions,
    ROUND(AVG(a.discharge_date - a.admission_date), 2) AS avg_los_days
FROM admissions a
GROUP BY TO_CHAR(a.admission_date, 'YYYY-MM')
ORDER BY admission_month;

-- Query 4: Currently Admitted Patients (Open Stays)
SELECT
    a.admission_id,
    a.patient_id,
    d.department_name,
    a.admission_type,
    a.admission_date,
    (DATE '2026-01-02' - a.admission_date) AS days_in_hospital_as_of_dataset_end
FROM admissions a
JOIN departments d ON d.department_id = a.department_id
WHERE a.discharge_date IS NULL
ORDER BY a.admission_date;

-- Query 5: Daily Department Bed Occupancy & Available Beds (Midnight Census, Discharge Exclusive)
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
    d.department_name,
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
GROUP BY c.census_date, d.department_name, d.bed_capacity
ORDER BY occupancy_pct DESC, c.census_date ASC
FETCH FIRST 20 ROWS ONLY;

-- Query 6: Top 10 Hospital-Wide Peak Occupancy Days
WITH bounds AS (
    SELECT MIN(admission_date) AS min_dt,
           GREATEST(MAX(admission_date), MAX(discharge_date)) AS max_dt
    FROM admissions
),
calendar AS (
    SELECT (b.min_dt + LEVEL - 1) AS census_date
    FROM bounds b
    CONNECT BY LEVEL <= (b.max_dt - b.min_dt + 1)
),
daily_hospital AS (
    SELECT
        c.census_date,
        COUNT(a.admission_id) AS occupied_beds,
        (SELECT SUM(bed_capacity) FROM departments) AS total_beds
    FROM calendar c
    LEFT JOIN admissions a
        ON a.admission_date <= c.census_date
       AND (a.discharge_date IS NULL OR a.discharge_date > c.census_date)
    GROUP BY c.census_date
)
SELECT
    census_date,
    occupied_beds,
    total_beds,
    (total_beds - occupied_beds) AS available_beds,
    ROUND(100 * occupied_beds / total_beds, 2) AS occupancy_pct
FROM daily_hospital
ORDER BY occupancy_pct DESC, census_date ASC
FETCH FIRST 10 ROWS ONLY;

-- Query 7: Data Quality Audit - Potential Overlapping Stays for Same Patient
SELECT
    a.patient_id,
    a.admission_id AS admission_1,
    b.admission_id AS admission_2,
    a.admission_date AS start_1,
    a.discharge_date AS end_1,
    b.admission_date AS start_2,
    b.discharge_date AS end_2
FROM admissions a
JOIN admissions b
    ON a.patient_id = b.patient_id
   AND a.admission_id < b.admission_id
   AND a.admission_date < NVL(b.discharge_date, DATE '2099-12-31')
   AND b.admission_date < NVL(a.discharge_date, DATE '2099-12-31')
ORDER BY a.patient_id, a.admission_id;

-- Query 8: Same-Day Discharge Verification (LOS = 0 Days)
SELECT
    a.admission_id,
    a.patient_id,
    d.department_name,
    a.admission_type,
    a.admission_date,
    a.discharge_date,
    (a.discharge_date - a.admission_date) AS los_days
FROM admissions a
JOIN departments d ON d.department_id = a.department_id
WHERE a.discharge_date = a.admission_date;
