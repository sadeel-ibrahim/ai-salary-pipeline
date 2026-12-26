# AI Salary & Economic Pipeline (Local Windows Runner)

Local reproducible substitute for AWS Glue using Python (pandas, pyarrow, duckdb, pycountry) and PowerShell.

## Quick Run
- `.\run_pipeline.ps1`
- `python jobs/country_mapper.py`
- `python jobs/build_economics_mart.py`
- `python jobs/validate_quality.py`

## Outputs
- `data/clean/country_economics_2024.csv` (120 countries; 116 matched with 2024 inflation; CUB, LBN, LKA, SYR null)
- `data/clean/global_inflation_long.parquet` (7,928 rows)
- `data/clean/economic_clean.duckdb`
- `data/quarantine/*_quarantine.csv` (Kosovo)
- `docs/data_sources_and_licenses.md`

## Formulas
- `COL_Adjusted_Salary = Nominal_Salary_USD / (Cost_of_Living_Index / 100)`
- `Real_Purchasing_Power = COL_Adjusted_Salary / (1 + Inflation_Rate_Pct / 100)`
- `Purchasing_Power_Gap_USD = Nominal_Salary_USD - Real_Purchasing_Power`
- `Purchasing_Power_Gap_Pct = (Purchasing_Power_Gap_USD / Nominal_Salary_USD) * 100`

## Team Contribution (~50/50)
| Member | Responsibilities |
| --- | --- |
| Manar Maan | Planning/initial pipeline setup, core ingestion/cleaning scope, and dashboard/visualization integration |
| Sadeel Ibrahim | ISO-3 mapping & governance (rules 6-9), `reports/dq_results.json`, `docs/*`, `sql/analytics_queries.sql`, `run_pipeline.ps1`, and repo audit |

## Limitations
- Geographic skew: US records represent roughly 75% of salaries after deduplication; analytical country rankings use `HAVING COUNT(*) >= 5`.
- Temporal mismatch: Cost-of-Living data is a 2024 snapshot while salary records span 2020-2023.
- Missing inflation values: `CUB`, `LBN`, `LKA`, and `SYR` are kept as `null` for 2024 inflation without synthetic imputation; `Kosovo` is quarantined for audit.

## Cost & Security
- Local execution (zero cloud cost), no secrets or `.env` files committed to `main`, verified via clean `git clone` audits.
## Benchmark (Local Sample Read)
- `global_inflation_long.parquet` (7,928 rows via pandas): 631.40 ms; `country_economics_2024.csv` (120 rows via pandas): 15.79 ms.
- `economic_clean.duckdb` (`cost_of_living_2024`, 120 rows `COUNT(*)`): 4.21 ms; tables: `cost_of_living_2024`, `inflation_long`.
