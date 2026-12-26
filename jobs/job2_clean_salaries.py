
from pathlib import Path
import json
import pandas as pd
import duckdb
from country_mapper import to_iso3

ROOT = Path(__file__).resolve().parents[1]

RAW_DIR = ROOT / "data" / "raw" / "salaries"
CLEAN_DIR = ROOT / "data" / "clean"
QUARANTINE_DIR = ROOT / "data" / "quarantine"
REPORT_DIR = ROOT / "reports"

for folder in [CLEAN_DIR, QUARANTINE_DIR, REPORT_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Read latest raw partition
files = sorted(RAW_DIR.glob("*/data_with_metadata.csv"))

if not files:
    raise FileNotFoundError("Run Job 1 first.")

df = pd.read_csv(files[-1])

raw_count = len(df)

print("Starting Job 2: Salary Cleaning")
print(f"Raw rows: {raw_count}")

# Original columns without ingestion metadata
metadata = [
    "source_file_name",
    "ingestion_timestamp",
    "batch_id"
]

original_columns = [
    c for c in df.columns if c not in metadata
]

# Convert numeric columns
for col in [
    "salary",
    "salary_in_usd",
    "work_year",
    "remote_ratio"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Convert country codes to ISO-3
df["employee_residence_iso3"] = (
    df["employee_residence"].apply(to_iso3)
)

df["company_location_iso3"] = (
    df["company_location"].apply(to_iso3)
)

# Data Quality Rules
rules = {
    "DQ_1": (
        df["salary"].gt(0)
        & df["salary_in_usd"].gt(0)
    ),

    "DQ_2": ~df.duplicated(
        subset=original_columns,
        keep="first"
    ),

    "DQ_3": df["experience_level"].isin(
        ["EN", "MI", "SE", "EX"]
    ),

    "DQ_4": df["remote_ratio"].isin(
        [0, 50, 100]
    ),

    "DQ_5": (
        df["work_year"].between(2020, 2026)
        & df["work_year"].mod(1).eq(0)
    ),

    "ISO3_CHECK": (
        df["employee_residence_iso3"].notna()
        & df["company_location_iso3"].notna()
    )
}

# Collect quality results
results = {}
df["quarantine_reason"] = ""

for rule_name, valid in rules.items():
    valid = valid.fillna(False)

    passed = int(valid.sum())
    failed = int((~valid).sum())

    results[rule_name] = {
        "passed": passed,
        "failed": failed,
        "pass_percentage": round(
            passed / raw_count * 100, 2
        ) if raw_count else 0,
        "status": "PASS" if failed == 0 else "FAIL"
    }

    df.loc[~valid, "quarantine_reason"] += (
        rule_name + ";"
    )

    print(
        f"{rule_name}: "
        f"passed={passed}, failed={failed}"
    )

# Separate clean and rejected records
clean = df[df["quarantine_reason"] == ""].copy()

quarantine = df[
    df["quarantine_reason"] != ""
].copy()

clean = clean.drop(columns=["quarantine_reason"])

# Save clean data using DuckDB
con = duckdb.connect()

con.register("clean_data", clean)

con.table("clean_data").write_parquet(
    str(CLEAN_DIR / "salaries_clean.parquet")
)

con.close()

# Save rejected records
quarantine.to_csv(
    QUARANTINE_DIR / "salaries_quarantine.csv",
    index=False
)

# DQ 10: Row reconciliation
balanced = raw_count == len(clean) + len(quarantine)

results["DQ_10"] = {
    "raw_rows": raw_count,
    "clean_rows": len(clean),
    "quarantine_rows": len(quarantine),
    "status": "PASS" if balanced else "FAIL"
}

# Save Manar's quality report separately
with open(
    REPORT_DIR / "dq_salaries_results.json",
    "w",
    encoding="utf-8"
) as f:
    json.dump(results, f, indent=4)

print("-" * 50)
print(f"Raw rows: {raw_count}")
print(f"Clean rows: {len(clean)}")
print(f"Quarantine rows: {len(quarantine)}")
print(f"DQ 10: {results['DQ_10']['status']}")

if not balanced:
    raise RuntimeError("Row reconciliation failed.")

print("Job 2 completed successfully.")
