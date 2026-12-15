```mermaid
erDiagram
    DEPARTMENTS ||--o{ ADMISSIONS : contains
    DEPARTMENTS {
        number department_id PK
        varchar department_name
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
