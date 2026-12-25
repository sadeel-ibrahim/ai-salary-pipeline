# Data Sources, Licenses, and Quality Rules

## 1. Local Development Substitute Note
This pipeline executes data integration, ISO-3 standardization, quarantine routing, and analytical mart building locally in Windows PowerShell (Python 3.14.11, pandas, pyarrow, duckdb, pycountry) as a reproducible substitute for AWS Glue pending confirmation from Dr. Mohammad Al-Alwan.

## 2. Datasets & Scope
- **Cost of Living 2024 (data/raw_local/Cost_of_Living_Index_by_Country_2024.xlsx -> cost_of_living_2024.csv):** 121 raw rows; 120 mapped to ISO-3 (data/clean/cost_of_living_2024_iso3.csv).
- **Global Inflation Data (data/raw_local/global_inflation_data.xlsx -> global_inflation_data.csv):** 196 raw rows (1980–2024); 195 mapped to ISO-3 (data/clean/global_inflation_iso3.csv), melted into 7,928 non-null rows (data/clean/global_inflation_long.parquet).
- **Salaries Reference (data/raw_local/ds_salaries.xlsx):** Retained as a team reference dataset (3,755 rows, 2020–2023) outside the country-economics join.
- **Joined Mart (data/clean/country_economics_2024.csv & data/clean/economic_clean.duckdb):** 120 countries in 2024; 116 matched with 2024 inflation.

## 3. Quarantine & Missingness Log
- **Unmapped ISO-3 (data/quarantine/):** Kosovo / Kosovo (Disputed Territory) is isolated (unmapped_country_iso3) because it lacks a standard ISO 3166-1 alpha-3 code in pycountry.
- **Missing 2024 Inflation in Left Join:** CUB (Cuba), LBN (Lebanon), LKA (Sri Lanka), and SYR (Syria) remain in country_economics_2024.csv with inflation_2024 as null to preserve cost-of-living coverage.

## 4. Quality Rules (6–9)
- **Rule 6 — ISO-3 Key Integrity:** Every row in data/clean/*_iso3.csv must have a non-null 3-letter uppercase ISO-3 code with no duplicates on the join key (iso3 for 2024 mart).
- **Rule 7 — Quarantine Auditability:** Any unmapped country entity must be written to data/quarantine/ with quarantine_reason rather than silently dropped.
- **Rule 8 — Temporal & Numeric Validity:** Melted year values must be valid integers (1980–2024) and inflation_rate must be numeric (non-null rows only in global_inflation_long.parquet).
- **Rule 9 — Left-Join Completeness & Null Disclosure:** Joining cost_of_living_2024 with inflation_long (year = 2024) must preserve all 120 clean cost-of-living rows and explicitly report unmatched keys (CUB, LBN, LKA, SYR).
