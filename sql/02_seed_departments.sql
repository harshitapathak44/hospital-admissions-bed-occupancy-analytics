-- 02_seed_departments.sql
-- Seed reference data for the 6 hospital departments (Total Configured Beds = 205)

INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('Cardiology', 'Cardiac Ward', 32);
INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('Neurology', 'Neuro Ward', 26);
INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('Orthopedics', 'Ortho Ward', 40);
INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('General Medicine', 'Medical Ward', 55);
INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('Pediatrics', 'Children Ward', 28);
INSERT INTO departments (department_name, ward_name, bed_capacity) VALUES ('Oncology', 'Oncology Ward', 24);
COMMIT;
