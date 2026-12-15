# Data dictionary

## Admissions
- admission_id: unique encounter/admission identifier.
- patient_id: pseudonymous patient key; synthetic.
- department / ward: care unit.
- admission_date: date patient is admitted.
- discharge_date: discharge date; blank means currently admitted.
- admission_type: Emergency, Elective, Referral.
- gender: synthetic demographic category.
- age: age in years; invalid values are nulled during cleaning.
- bed_capacity: configured beds for the department.
- length_of_stay_days: discharge_date minus admission_date; same-day discharge = 0; open stays are null.
- is_same_day_discharge / is_currently_admitted: derived flags.
- admission_month / admission_year: derived date dimensions.

## Department bed capacity
Cardiology 32; Neurology 26; Orthopedics 40; General Medicine 55; Pediatrics 28; Oncology 24.

## Occupancy definition
Midnight census: an admission occupies a bed when admission_date <= census_date and (discharge_date is blank OR discharge_date > census_date). The discharge date is exclusive. Occupancy % = occupied admissions / configured department beds * 100. This is a simplified teaching definition; real hospitals may use midnight census rules, staffed beds, temporary closures, transfers, and bed-level records.
