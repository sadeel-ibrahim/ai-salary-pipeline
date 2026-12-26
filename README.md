<div align="center">

# AI Salary & Economic Pipeline

### Global AI Salaries | Economic Indicators | Purchasing Power

![Python](https://img.shields.io/badge/Python-Data%20Engineering-2563EB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-Analytics-0891B2?logo=duckdb&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-0E7490?logo=streamlit&logoColor=white)
![Pipeline](https://img.shields.io/badge/Last%20Local%20Test-Passed-059669)
![Coverage](https://img.shields.io/badge/Economic%20Coverage-99.57%25-0284C7)

**2,584 clean salary records | 78 countries | 4 work years**

</div>

## 👥 Team Members

- **Manar Ma`n Abu Irsheid**
- **Sadeel Ibrahim Aladamat**

## Project Overview

An end-to-end Data Engineering project integrating global AI salary data with economic indicators to analyze nominal salaries, cost of living, inflation, and estimated purchasing power.

The pipeline runs locally on Windows using Python, Pandas, DuckDB, PyArrow, PyCountry, and PowerShell as a reproducible alternative to cloud-based ETL services such as AWS Glue.

## Data Sources

| Source | Description | Raw Records |
| --- | --- | ---: |
| AI Salaries | Global AI and data-related salaries | 3,755 |
| Cost of Living | Country-level economic indicators for 2024 | 121 |
| Global Inflation | Historical country-level inflation data | 196 |
| World Bank API | Annual inflation indicators, 2020-2024 | 1,330 |

Source documentation and licensing information are available in [Data Sources and Licenses](docs/data_sources_and_licenses.md).

## Pipeline Architecture

```mermaid
flowchart TD
    A[CSV Sources] --> C[Job 1: Raw Ingestion]
    B[World Bank API] --> C
    C --> D[Raw Layer]
    D --> E[Job 2: Cleaning and Quality]
    E --> F[Clean Layer and Economic Mart]
    E --> Q[Quarantine and Quality Reports]
    F --> G[Job 3: Data Integration]
    G --> H[Curated Layer and Star Schema]
    H --> I[Streamlit Analytics Dashboard]
    Q -.-> I
    classDef source fill:#DBEAFE,stroke:#2563EB,color:#172554
    classDef process fill:#164E63,stroke:#22D3EE,color:#FFFFFF
    classDef storage fill:#CFFAFE,stroke:#0891B2,color:#164E63
    classDef quality fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef dashboard fill:#1E3A8A,stroke:#38BDF8,color:#FFFFFF
    class A,B source
    class C,E,G process
    class D,F,H storage
    class Q quality
    class I dashboard
```

### Job 1 - Raw Data Ingestion

- Ingest CSV datasets and World Bank API data.
- Store raw data in date-based partitions.
- Add ingestion metadata, timestamps, source filenames, and batch identifiers.

### Job 2 - Data Cleaning and Quality

- Convert numeric fields to appropriate data types.
- Standardize country identifiers using ISO-3 codes.
- Remove duplicate salary records according to the configured deduplication rule.
- Validate salary values, experience levels, remote ratios, and work years.
- Validate economic indicators and country identifiers.
- Separate rejected records into quarantine files.
- Generate data quality reports.
- Build and validate the economic data mart.

### Job 3 - Data Integration

- Integrate salary records with cost-of-living indicators using ISO-3 country codes.
- Integrate World Bank inflation data using country and work year.
- Preserve unmatched economic values as NULL.
- Calculate estimated purchasing power metrics.
- Validate row reconciliation and referential integrity.
- Build a DuckDB star schema and export curated Parquet files.

## Technology Stack

| Component | Technologies |
| --- | --- |
| Programming and processing | Python, Pandas, PyCountry |
| Storage and analytics | DuckDB, PyArrow, Parquet |
| Automation | PowerShell |
| Visualization | Streamlit, Plotly |
| Version control | Git and GitHub |

## Quick Run

### 1. Clone the repository

```cmd
git clone https://github.com/sadeel-ibrahim/ai-salary-pipeline.git
cd ai-salary-pipeline
```

### 2. Prepare the source datasets

Create `data/raw_local/` if it does not exist and place the three original CSV datasets in it:

```text
data/raw_local/
  ds_salaries.csv
  Cost_of_Living_Index_by_Country_2024.csv
  global_inflation_data.csv
```

> **Important:** Local source datasets must be supplied separately after a fresh clone. See `docs/data_sources_and_licenses.md` for source and licensing information. Filenames must match the ingestion script exactly. Internet access is required for World Bank API ingestion.

### 3. Create a virtual environment and install dependencies

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

### 4. Run the complete pipeline from Windows CMD

```cmd
powershell -ExecutionPolicy Bypass -File run_pipeline.ps1
```

### 5. Launch the interactive dashboard

```cmd
python -m streamlit run dashboard/app.py
```

Open [http://localhost:8501](http://localhost:8501).

## Pipeline Execution Results

The following results reflect the final observed local pipeline execution.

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
| Economic data coverage | **99.57%** |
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

| Final observed validation | Result |
| --- | --- |
| Economic DQ 6 | PASS (435/435) |
| Economic DQ 7 | PASS (4/4) |
| Economic DQ 8 | PASS (7,928/7,928) |
| Economic DQ 9 | PASS (120/120) |
| Salary row reconciliation | PASS |
| Curated referential integrity | PASS |

## Star Schema

The curated analytical database contains:

- `fact_salary_econ`: Salary records and integrated economic indicators.
- `dim_country`: Country identifiers, names, and region-group placeholder.
- `dim_year`: Work years and period labels.

The fact table is logically related to the dimensions through `iso3_code` and `year`.

```mermaid
flowchart LR
    C[dim_country] -->|iso3_code| F[fact_salary_econ]
    Y[dim_year] -->|year| F
    classDef dim fill:#CFFAFE,stroke:#0891B2,color:#164E63
    classDef fact fill:#1E3A8A,stroke:#38BDF8,color:#FFFFFF
    class C,Y dim
    class F fact
```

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

### Key Performance Indicators

| KPI | Final observed dashboard |
| --- | ---: |
| Salary Records | 2,584 |
| Average Salary (USD) | $133,409 |
| Average Real Purchasing Power | $190,012 |
| Economic Data Coverage | 99.57% |

The Streamlit dashboard includes six analytical sections:

| Section | Purpose |
| --- | --- |
| Overview | Key indicators and overall salary analysis |
| Country Analysis | Geographic salary comparisons |
| Economic Analysis | Inflation, cost of living and estimated purchasing power |
| Data Quality | Validation and coverage insights |
| Data Explorer | Explore and download filtered records |
| Pipeline Architecture | Explain the data engineering workflow |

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
- `reports/dq_results.json`
- `reports/dq_salaries_results.json`
- `reports/dq_world_bank_results.json`
- `reports/dq_integration_results.json`
- `docs/data_sources_and_licenses.md`

## Team Contribution (~50/50)

| Member | Responsibilities |
| --- | --- |
| Manar Ma`n Abu Irsheid | Planning/initial pipeline setup, core ingestion/cleaning scope, and dashboard/visualization integration |
| Sadeel Ibrahim Aladamat | ISO-3 mapping & governance (rules 6-9), `reports/dq_results.json`, `docs/*`, `sql/analytics_queries.sql`, `run_pipeline.ps1`, and repo audit |

## Limitations

- Geographic skew: United States records represent approximately 73.3% of the cleaned salary dataset.
- Country rankings require at least five salary records to reduce small-sample distortion.
- Salary records cover 2020-2023, while cost-of-living indicators represent a 2024 reference snapshot.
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

---

<div align="center">

**AI Salary & Economic Pipeline**

Data Engineering Project | Manar Ma`n Abu Irsheid & Sadeel Ibrahim Aladamat

</div>
