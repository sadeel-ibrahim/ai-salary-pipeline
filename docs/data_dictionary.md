# Data Dictionary — AI Salary Pipeline

## Core Tables & Catalog Entities
- **Regional Tables (Catalog):** Three regional tables mapped via `ISO-3` country codes for cross-dataset joins.
- **Cost of Living (`cost_of_living_2024.parquet`):** Cost-of-living indices and living-expense indicators by country (`ISO-3`).
- **Global Inflation (`global_inflation_long.parquet`):** Long-format annual inflation series (including 2024).
- **Country Economics Mart (`country_economics_2024.csv` / DuckDB `economic_clean.duckdb`):** Consolidated 2024 country-level indicators linked to `ds_salaries`.

## Missing Values & Quarantine Rules
- **Inflation 2024 `NULL`s:** Explicitly preserved/documented for `CUB`, `LBN`, `LKA`, and `SYR` rather than silently imputed.
- **Quarantine:** `Kosovo` is isolated in quarantine for audit and governance review.
