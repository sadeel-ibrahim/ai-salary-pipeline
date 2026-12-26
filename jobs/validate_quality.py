import json
from pathlib import Path
import pandas as pd
import duckdb

clean_dir = Path("data/clean")
quarantine_dir = Path("data/quarantine")
report_path = Path("reports/dq_results.json")

col_clean = pd.read_csv(clean_dir / "cost_of_living_2024_iso3.csv")
inf_clean = pd.read_csv(clean_dir / "global_inflation_iso3.csv")
inf_long = duckdb.read_parquet(
    str(clean_dir / "global_inflation_long.parquet")
).df()
mart = pd.read_csv(clean_dir / "country_economics_2024.csv")

# Rule 6: ISO-3 key integrity & uniqueness in 2024 mart
r6_total = len(col_clean) + len(inf_clean) + len(mart)
r6_col_ok = int(col_clean["iso3"].astype(str).str.fullmatch(r"[A-Z]{3}").sum())
r6_inf_ok = int(inf_clean["iso3"].astype(str).str.fullmatch(r"[A-Z]{3}").sum())
r6_mart_ok = int(mart["iso3"].nunique())
r6_passed = r6_col_ok + r6_inf_ok + r6_mart_ok
r6_failed = r6_total - r6_passed
r6_ok = r6_failed == 0

# Rule 7: Quarantine auditability
q_files = list(quarantine_dir.glob("*_quarantine.csv"))
r7_total = len(q_files)
r7_passed = sum(1 for f in q_files if "quarantine_reason" in pd.read_csv(f).columns)
r7_failed = r7_total - r7_passed
r7_ok = r7_total >= 2 and r7_failed == 0

# Rule 8: Temporal & numeric validity
r8_total = len(inf_long)
r8_mask = (
    pd.api.types.is_integer_dtype(inf_long["year"])
    & inf_long["year"].between(1980, 2024)
    & pd.api.types.is_numeric_dtype(inf_long["inflation_rate"])
    & inf_long["inflation_rate"].notna()
)
r8_passed = int(r8_mask.sum())
r8_failed = r8_total - r8_passed
r8_ok = r8_failed == 0

# Rule 9: Left-join completeness & null disclosure
expected_missing = {"CUB", "LBN", "LKA", "SYR"}
actual_missing = set(mart.loc[mart["inflation_2024"].isna(), "iso3"])
r9_total = len(col_clean)
r9_ok = len(mart) == len(col_clean) and actual_missing == expected_missing
r9_passed = len(mart) if r9_ok else min(len(mart), len(col_clean))
r9_failed = r9_total - r9_passed if not r9_ok else 0

rules_summary = [
    (6, "iso3_key_integrity_and_uniqueness", "data/clean", r6_ok, r6_passed, r6_failed, r6_total, "quarantine"),
    (7, "quarantine_auditability", "data/quarantine", r7_ok, r7_passed, r7_failed, r7_total, "flag_missing_reason"),
    (8, "temporal_and_numeric_validity", "global_inflation_long.parquet", r8_ok, r8_passed, r8_failed, r8_total, "drop_or_quarantine"),
    (9, "left_join_completeness_and_null_disclosure", "country_economics_2024.csv", r9_ok, r9_passed, r9_failed, r9_total, "preserve_null_and_document"),
]

rules_json = []
for rule_id, name, source, ok, passed, failed, total, action in rules_summary:
    rate = round((passed / total) * 100, 2) if total > 0 else 0.0
    print(f"Rule {rule_id}: {'PASS' if ok else 'FAIL'} ({passed}/{total} = {rate}%)")
    rules_json.append({
        "rule_id": rule_id,
        "name": name,
        "source": source,
        "status": "PASS" if ok else "FAIL",
        "passed": passed,
        "failed": failed,
        "pass_rate_pct": rate,
        "action_on_fail": action,
    })

report = {
    "meta": {
        "project": "ai-salary-pipeline",
        "owner": "Sadeel Al-Adhamat",
        "partner": "Manar",
        "branch": "main",
        "scope_note": "Rules 6-9 generated automatically from jobs/validate_quality.py"
    },
    "summary": {
        "rules_6_to_9_status": "PASS" if all(x[3] for x in rules_summary) else "FAIL",
        "quarantined_entities": ["Kosovo"],
        "inflation_2024_null_countries": sorted(actual_missing)
    },
    "rules_6_to_9": rules_json,
    "quarantine_details": [
        {
            "entity": "Kosovo",
            "target_path": "data/quarantine/*_quarantine.csv",
            "reason": "Unmapped / non-standard ISO-3 country mapping during normalization audit"
        }
    ],
    "inflation_2024_null_documentation": {
        "countries": sorted(actual_missing),
        "treatment": "Preserved as null (no synthetic imputation)",
        "reason": "Missing 2024 inflation coverage in source dataset/join"
    }
}

report_path.parent.mkdir(parents=True, exist_ok=True)
report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(f"Updated {report_path}")

for name, ok in [("Rule 6", r6), ("Rule 7", r7), ("Rule 8", r8), ("Rule 9", r9)]:
    print(f"{name}: {'PASS' if ok else 'FAIL'}")

if not all([r6, r7, r8, r9]):
    raise RuntimeError("Data quality validation failed.")

print("All economic data quality rules passed.")