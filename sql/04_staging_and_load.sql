-- Stage the cleaned CSV exactly as exported by src/clean_data.py.
CREATE TABLE admissions_stage (
    admission_id VARCHAR2(12),
    patient_id VARCHAR2(12),
    department VARCHAR2(60),
    ward VARCHAR2(60),
    admission_date DATE,
    discharge_date DATE,
    admission_type VARCHAR2(20),
    gender VARCHAR2(12),
    age NUMBER(3),
    bed_capacity NUMBER(5),
    status VARCHAR2(20)
);

-- After SQL*Loader populates ADMISSIONS_STAGE:
INSERT INTO admissions (
    admission_id, patient_id, department_id, admission_date, discharge_date,
    admission_type, gender, age, status
)
SELECT s.admission_id, s.patient_id, d.department_id,
       s.admission_date, s.discharge_date, s.admission_type,
       s.gender, s.age, s.status
FROM admissions_stage s
JOIN departments d ON UPPER(TRIM(d.department_name))=UPPER(TRIM(s.department))
WHERE NOT EXISTS (
    SELECT 1 FROM admissions a WHERE a.admission_id=s.admission_id
);
COMMIT;
