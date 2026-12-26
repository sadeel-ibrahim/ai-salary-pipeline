# AI Salary & Economic Pipeline

An end-to-end Data Engineering project integrating global AI salary data with economic indicators to analyze nominal salaries, cost of living, inflation, and estimated purchasing power.

The pipeline runs locally on Windows using Python, Pandas, DuckDB, PyArrow, PyCountry, and PowerShell as a reproducible alternative to cloud-based ETL services such as AWS Glue.

## Data Sources

| Source | Description | Raw Records |
| --- | --- | ---: |
| AI Salaries | Global AI and data-related salaries | 3,755 |
| Cost of Living | Country-level economic indicators for 2024 | 121 |
| Global Inflation | Historical country-level inflation data | 196 |
| World Bank API | Annual inflation indicators, 2020–2024 | 1,330 |

Source documentation and licensing information are available in `docs/data_sources_and_licenses.md`.

## Pipeline Architecture

### Job 1 — Raw Data Ingestion

- Ingest CSV datasets and World Bank API data.
- Store raw data in date-based partitions.
- Add ingestion metadata, timestamps, source filenames, and batch identifiers.

### Job 2 — Data Cleaning and Quality

- Convert numeric fields to appropriate data types.
- Standardize country identifiers using ISO-3 codes.
- Remove duplicate salary records according to the configured deduplication rule.
- Validate salary values, experience levels, remote ratios, and work years.
- Validate economic indicators and country identifiers.
- Separate rejected records into quarantine files.
- Generate data quality reports.
- Build and validate the economic data mart.

### Job 3 — Data Integration

- Integrate salary records with cost-of-living indicators using ISO-3 country codes.
- Integrate World Bank inflation data using country and work year.
- Preserve unmatched economic values as NULL.
- Calculate estimated purchasing power metrics.
- Validate row reconciliation and referential integrity.
- Build a DuckDB star schema and export curated Parquet files.

## Technology Stack

- Python
- Pandas
- DuckDB
- PyArrow
- PyCountry
- PowerShell
- Streamlit
- Plotly
- Git and GitHub

## Quick Run

Install dependencies:

```cmd
python -m pip install -r requirements.txt
```

Run the complete pipeline from Windows CMD:

```cmd
powershell -ExecutionPolicy Bypass -File run_pipeline.ps1
```

Launch the interactive dashboard:

```cmd
python -m streamlit run dashboard/app.py
```

Open the dashboard at:

http://localhost:8501

## Pipeline Execution Results

| Metric | Result |
| --- | ---: |
| Raw salary records | 3,755 |
| Clean salary records | 2,584 |
| Quarantined salary records | 1,171 |
| Raw World Bank records | 1,330 |
| Clean World Bank records | 885 |
| Quarantined World Bank records | 445 |
| Clean cost-of-living countries | 120 |
| Historical inflation observations | 7,928 |
| Curated fact records | 2,584 |
| Country dimension records | 78 |
| Year dimension records | 4 |
| Complete economic records | 2,573 |
| Incomplete economic records | 11 |
| Economic data coverage | 99.57% |
| Country orphan records | 0 |
| Year orphan records | 0 |

## Data Quality Rules

| Rule | Description |
| --- | --- |
| DQ 1 | Positive salary values |
| DQ 2 | Duplicate salary record detection |
| DQ 3 | Valid experience levels |
| DQ 4 | Valid remote work ratios |
| DQ 5 | Valid work years |
| DQ 6 | ISO-3 key integrity and economic mart uniqueness |
| DQ 7 | Quarantine auditability |
| DQ 8 | Temporal and numeric validity |
| DQ 9 | Left-join completeness and missing-value disclosure |
| DQ 10 | Row reconciliation |

Additional World Bank validation checks include country-code validity, year range, missing inflation values, duplicate country-year records, and indicator identity.

Rejected records are preserved in quarantine files with rejection reasons.

Economic validation rules 6–9, salary row reconciliation, and curated referential integrity passed during the final observed pipeline execution.

## Star Schema

The curated analytical database contains:

- `fact_salary_econ`: Salary records and integrated economic indicators.
- `dim_country`: Country identifiers, names, and region-group placeholder.
- `dim_year`: Work years and period labels.

The fact table is logically related to the dimensions through `iso3_code` and `year`.

## Formulas

```text
COL_Adjusted_Salary =
    Nominal_Salary_USD / (Cost_of_Living_Index / 100)

Real_Purchasing_Power =
    COL_Adjusted_Salary / (1 + Inflation_Rate_Pct / 100)

Purchasing_Power_Gap_USD =
    Nominal_Salary_USD - Real_Purchasing_Power

Purchasing_Power_Gap_Pct =
    (Purchasing_Power_Gap_USD / Nominal_Salary_USD) * 100
```

Negative purchasing power gaps indicate that estimated purchasing power exceeds nominal salary. Positive gaps indicate that estimated purchasing power is lower.

## Interactive Dashboard

The Streamlit dashboard includes six analytical sections:

- Overview
- Country Analysis
- Economic Analysis
- Data Quality
- Data Explorer
- Pipeline Architecture

Interactive features include:

- Work year filtering
- Country filtering
- Experience level filtering
- Job title filtering
- Reset filters
- Dynamic KPI calculations
- Interactive Plotly visualizations
- Filtered CSV downloads

## Main Outputs

### Clean Layer

- `data/clean/salaries_clean.parquet`
- `data/clean/world_bank_inflation.parquet`
- `data/clean/global_inflation_long.parquet`
- `data/clean/cost_of_living_2024.parquet`
- `data/clean/country_economics_2024.csv`
- `data/clean/economic_clean.duckdb`

### Curated Layer

- `data/curated/salary_analytics.duckdb`
- `data/curated/fact_salary_econ.parquet`
- `data/curated/dim_country.parquet`
- `data/curated/dim_year.parquet`

### Quality and Governance

- `data/quarantine/*_quarantine.csv`
- `reports/dq_salaries_results.json`
- `reports/dq_world_bank_results.json`
- `reports/dq_integration_results.json`
- `docs/data_sources_and_licenses.md`

## Team Contribution (~50/50)

| Member | Responsibilities |
| --- | --- |
| Manar Maan | Planning/initial pipeline setup, core ingestion/cleaning scope, and dashboard/visualization integration |
| Sadeel Ibrahim | ISO-3 mapping & governance (rules 6-9), `reports/dq_results.json`, `docs/*`, `sql/analytics_queries.sql`, `run_pipeline.ps1`, and repo audit |

## Limitations

- Geographic skew: United States records represent approximately 73.3% of the cleaned salary dataset.
- Country rankings require at least five salary records to reduce small-sample distortion.
- Salary records cover 2020–2023, while cost-of-living indicators represent a 2024 reference snapshot.
- Missing economic values are preserved as NULL without synthetic imputation.
- The 2024 economic mart contains four countries with missing inflation values: CUB, LBN, LKA, and SYR.
- Kosovo records are quarantined during ISO-3 mapping.
- Identical salary records are treated as duplicates under the configured rule, although identical observations may represent different individuals.
- Purchasing power is an estimated analytical metric, not an official PPP conversion or a cumulative constant-price salary measure.
- Analytical findings are descriptive rather than causal.
- Country region grouping is not yet implemented.

## Cost and Security

- Local execution with no cloud service charges.
- Generated datasets and local environment files should be managed according to repository policies.
- Credentials and secrets must not be committed to version control.

## Performance and Compatibility

DuckDB is used for Parquet reading in the validation and curated integration stages.

This avoids a PyArrow Parquet-reading runtime crash observed on the local Windows environment. Performance measurements are hardware-dependent and should be repeated after implementation changes.