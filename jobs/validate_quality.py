from pathlib import Path
import pandas as pd
import duckdb

clean_dir = Path("data/clean")
quarantine_dir = Path("data/quarantine")

col_clean = pd.read_csv(clean_dir / "cost_of_living_2024_iso3.csv")
inf_clean = pd.read_csv(clean_dir / "global_inflation_iso3.csv")
inf_long = duckdb.read_parquet(
    str(clean_dir / "global_inflation_long.parquet")
).df()
mart = pd.read_csv(clean_dir / "country_economics_2024.csv")

# Rule 6: ISO-3 key integrity & uniqueness in 2024 mart
r6 = (
    col_clean["iso3"].astype(str).str.fullmatch(r"[A-Z]{3}").all()
    and inf_clean["iso3"].astype(str).str.fullmatch(r"[A-Z]{3}").all()
    and mart["iso3"].nunique() == len(mart)
)

# Rule 7: Quarantine auditability
q_files = list(quarantine_dir.glob("*_quarantine.csv"))
r7 = len(q_files) >= 2 and all(
    "quarantine_reason" in pd.read_csv(f).columns for f in q_files
)

# Rule 8: Temporal & numeric validity
r8 = (
    pd.api.types.is_integer_dtype(inf_long["year"])
    and inf_long["year"].between(1980, 2024).all()
    and pd.api.types.is_numeric_dtype(inf_long["inflation_rate"])
    and inf_long["inflation_rate"].notna().all()
)

# Rule 9: Left-join completeness & null disclosure
expected_missing = {"CUB", "LBN", "LKA", "SYR"}
actual_missing = set(mart.loc[mart["inflation_2024"].isna(), "iso3"])
r9 = len(mart) == len(col_clean) and actual_missing == expected_missing

for name, ok in [("Rule 6", r6), ("Rule 7", r7), ("Rule 8", r8), ("Rule 9", r9)]:
    print(f"{name}: {'PASS' if ok else 'FAIL'}")



if not all([r6, r7, r8, r9]):
    raise RuntimeError("Data quality validation failed.")

print("All economic data quality rules passed.")
