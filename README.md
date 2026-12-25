# AI Salary & Economic Pipeline (Local Windows Runner)

Local reproducible substitute for AWS Glue using Python (pandas, pyarrow, duckdb, pycountry) and PowerShell.

## Quick Run
- python jobs/country_mapper.py
- python jobs/build_economics_mart.py
- python jobs/validate_quality.py

## Outputs
- data/clean/country_economics_2024.csv (120 countries; 116 matched with 2024 inflation; CUB, LBN, LKA, SYR null)
- data/clean/global_inflation_long.parquet (7,928 rows)
- data/clean/economic_clean.duckdb
- data/quarantine/*_quarantine.csv (Kosovo)
- docs/data_sources_and_licenses.md
-
-  ## Automated Pipeline
```powershell
.\run_pipeline.ps1
