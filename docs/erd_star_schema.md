# Star Schema (ERD)

`mermaid
erDiagram
    FACT_SALARY_ECON {
        string iso3_code FK
        int year
        float salary_usd
        float cost_of_living_idx
        float inflation_rate
    }
    DIM_COUNTRY {
        string iso3_code PK
        string country_name
        string region_group
    }
    DIM_YEAR {
        int year PK
        string period_label
    }
    DIM_COUNTRY ||--o{ FACT_SALARY_ECON : iso3_code
    DIM_YEAR ||--o{ FACT_SALARY_ECON : year
`

- Quarantine audit: Kosovo is isolated for review.
