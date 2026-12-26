import json
from pathlib import Path

import pandas as pd
import pycountry
import duckdb

RAW_DIR = Path("data/raw/world_bank_inflation")
CLEAN_DIR = Path("data/clean")
QUARANTINE_DIR = Path("data/quarantine")
REPORTS_DIR = Path("reports")

for folder in [CLEAN_DIR, QUARANTINE_DIR, REPORTS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

print("Starting Job 2: World Bank Cleaning")

# 1. Read latest JSON partition
files = sorted(
    RAW_DIR.glob("ingest_date=*/world_bank_inflation.json")
)

if not files:
    raise FileNotFoundError("World Bank JSON not found")

source = files[-1]

data = json.loads(source.read_text(encoding="utf-8-sig"))

df = pd.json_normalize(data[1])

# 2. Select and rename columns
df = df.rename(columns={
    "countryiso3code": "iso3",
    "country.value": "country_name",
    "date": "year",
    "value": "inflation_rate",
    "indicator.id": "indicator_id"
})

df = df[
    ["iso3", "country_name", "year",
     "inflation_rate", "indicator_id"]
].copy()

raw_rows = len(df)

# 3. Convert data types
df["iso3"] = df["iso3"].str.strip().str.upper()
df["year"] = pd.to_numeric(
    df["year"], errors="coerce"
).astype("Int64")

df["inflation_rate"] = pd.to_numeric(
    df["inflation_rate"], errors="coerce"
)

# 4. Data quality checks
valid_iso3 = {
    country.alpha_3 for country in pycountry.countries
}

checks = {
    "WB_DQ_1_ISO3": df["iso3"].isin(valid_iso3),
    "WB_DQ_2_YEAR": df["year"].between(2020, 2024),
    "WB_DQ_3_NOT_NULL": df["inflation_rate"].notna(),
    "WB_DQ_4_UNIQUE": ~df.duplicated(
        subset=["iso3", "year"]
    ),
    "WB_DQ_5_INDICATOR": (
        df["indicator_id"] == "FP.CPI.TOTL.ZG"
    )
}

valid = pd.Series(True, index=df.index)
reasons = pd.Series("", index=df.index)
results = {}

for rule, mask in checks.items():
    mask = mask.fillna(False)
    valid &= mask
    reasons.loc[~mask] += rule + ";"

    results[rule] = {
        "passed": int(mask.sum()),
        "failed": int((~mask).sum())
    }

    print(
        f"{rule}: passed={mask.sum()}, "
        f"failed={(~mask).sum()}"
    )

# 5. Split clean and quarantine
clean = df.loc[valid].copy()
quarantine = df.loc[~valid].copy()

quarantine["quarantine_reason"] = reasons.loc[~valid]

clean["source"] = "World Bank API"

# 6. Save Parquet using DuckDB
con = duckdb.connect()

con.register("clean_wb", clean)
con.execute("""
    COPY clean_wb
    TO 'data/clean/world_bank_inflation.parquet'
    (FORMAT PARQUET)
""")

con.close()

quarantine.to_csv(
    QUARANTINE_DIR / "world_bank_quarantine.csv",
    index=False
)

# 7. Row reconciliation
reconciliation = (
    raw_rows == len(clean) + len(quarantine)
)

report = {
    "source": str(source),
    "raw_rows": raw_rows,
    "clean_rows": len(clean),
    "quarantine_rows": len(quarantine),
    "rules": results,
    "row_reconciliation": reconciliation
}

(REPORTS_DIR / "dq_world_bank_results.json").write_text(
    json.dumps(report, indent=4),
    encoding="utf-8"
)

print("-" * 45)
print("Raw rows:", raw_rows)
print("Clean rows:", len(clean))
print("Quarantine rows:", len(quarantine))
print("Row reconciliation:", reconciliation)
print("World Bank Cleaning completed successfully.")