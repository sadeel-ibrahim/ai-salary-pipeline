
from pathlib import Path
import json
import duckdb
import pandas as pd
import pycountry

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
CURATED = ROOT / "data" / "curated"
REPORTS = ROOT / "reports"

CURATED.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

print("Starting Job 3: Data Integration")

# 1. Load clean datasets
salaries = duckdb.read_parquet(
    str(CLEAN / "salaries_clean.parquet")
).df()

economics = pd.read_csv(
    CLEAN / "country_economics_2024.csv"
)

inflation = duckdb.read_parquet(
    str(CLEAN / "world_bank_inflation.parquet")
).df()

# 2. Join salaries with cost of living
fact = salaries.merge(
    economics[["iso3", "col_index", "purchasing_power"]],
    left_on="employee_residence_iso3",
    right_on="iso3",
    how="left",
    validate="many_to_one"
).drop(columns=["iso3"])

# 3. Join inflation by country and salary year
fact = fact.merge(
    inflation[["iso3", "year", "inflation_rate"]],
    left_on=["employee_residence_iso3", "work_year"],
    right_on=["iso3", "year"],
    how="left",
    validate="many_to_one"
).drop(columns=["iso3", "year"])

fact = fact.rename(columns={
    "employee_residence_iso3": "iso3_code",
    "work_year": "year",
    "salary_in_usd": "salary_usd",
    "col_index": "cost_of_living_idx"
})

# 4. Purchasing power calculations
valid_col = fact["cost_of_living_idx"].where(
    fact["cost_of_living_idx"] > 0
)

valid_inflation = fact["inflation_rate"].where(
    fact["inflation_rate"] > -100
)

valid_salary = fact["salary_usd"].where(
    fact["salary_usd"] > 0
)

fact["COL_Adjusted_Salary"] = (
    fact["salary_usd"] / (valid_col / 100)
)

fact["Real_Purchasing_Power"] = (
    fact["COL_Adjusted_Salary"] /
    (1 + valid_inflation / 100)
)

fact["Purchasing_Power_Gap_USD"] = (
    fact["salary_usd"] -
    fact["Real_Purchasing_Power"]
)

fact["Purchasing_Power_Gap_Pct"] = (
    fact["Purchasing_Power_Gap_USD"] /
    valid_salary
) * 100

fact["col_reference_year"] = 2024

fact["integration_status"] = "COMPLETE"

fact.loc[
    fact["cost_of_living_idx"].isna(),
    "integration_status"
] = "MISSING_COL"

fact.loc[
    fact["inflation_rate"].isna(),
    "integration_status"
] = "MISSING_INFLATION"

fact.loc[
    fact["cost_of_living_idx"].isna() &
    fact["inflation_rate"].isna(),
    "integration_status"
] = "MISSING_BOTH"

# 5. Country dimension
def country_name(code):
    country = pycountry.countries.get(alpha_3=code)
    return country.name if country else code

dim_country = pd.DataFrame({
    "iso3_code": sorted(fact["iso3_code"].unique())
})

dim_country["country_name"] = (
    dim_country["iso3_code"].apply(country_name)
)

# Region mapping will be integrated later
dim_country["region_group"] = "Unknown"

# 6. Year dimension
dim_year = pd.DataFrame({
    "year": sorted(fact["year"].unique())
})

dim_year["period_label"] = (
    dim_year["year"].astype(str)
)

# 7. Integration quality checks
assert len(fact) == len(salaries), "Row count mismatch"

assert dim_country["iso3_code"].is_unique
assert dim_year["year"].is_unique

country_orphans = int(
    (~fact["iso3_code"].isin(
        dim_country["iso3_code"]
    )).sum()
)

year_orphans = int(
    (~fact["year"].isin(dim_year["year"])).sum()
)

assert country_orphans == 0
assert year_orphans == 0

# 8. Create DuckDB star schema
con = duckdb.connect(
    str(CURATED / "salary_analytics.duckdb")
)

con.register("fact_df", fact)
con.register("country_df", dim_country)
con.register("year_df", dim_year)

con.execute("BEGIN TRANSACTION")

con.execute("DROP TABLE IF EXISTS fact_salary_econ")
con.execute("DROP TABLE IF EXISTS dim_country")
con.execute("DROP TABLE IF EXISTS dim_year")

con.execute("""
    CREATE TABLE dim_country (
        iso3_code VARCHAR PRIMARY KEY,
        country_name VARCHAR,
        region_group VARCHAR
    )
""")

con.execute("""
    INSERT INTO dim_country
    SELECT * FROM country_df
""")

con.execute("""
    CREATE TABLE dim_year (
        year INTEGER PRIMARY KEY,
        period_label VARCHAR
    )
""")

con.execute("""
    INSERT INTO dim_year
    SELECT * FROM year_df
""")

con.execute("""
    CREATE TABLE fact_salary_econ AS
    SELECT * FROM fact_df
""")

con.execute("COMMIT")

# 9. Export curated Parquet using DuckDB
for table in [
    "fact_salary_econ",
    "dim_country",
    "dim_year"
]:
    con.table(table).write_parquet(
        str(CURATED / f"{table}.parquet")
    )

# 10. Integration quality report
report = {
    "input_salary_rows": len(salaries),
    "curated_fact_rows": len(fact),
    "country_dimension_rows": len(dim_country),
    "year_dimension_rows": len(dim_year),
    "missing_cost_of_living": int(
        fact["cost_of_living_idx"].isna().sum()
    ),
    "missing_inflation": int(
        fact["inflation_rate"].isna().sum()
    ),
    "complete_purchasing_power": int(
        fact["Real_Purchasing_Power"].notna().sum()
    ),
    "country_orphans": country_orphans,
    "year_orphans": year_orphans,
    "row_reconciliation": len(fact) == len(salaries),
    "referential_integrity": "PASS",
    "cost_of_living_reference_year": 2024
}

(REPORTS / "dq_integration_results.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print(json.dumps(report, indent=4))

con.close()

print("Job 3 completed successfully.")
