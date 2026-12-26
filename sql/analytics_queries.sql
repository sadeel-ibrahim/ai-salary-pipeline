-- Query 1: Cost of living & purchasing power summary (2024)
SELECT
    iso3,
    country_col,
    col_index,
    purchasing_power,
    inflation_2024
FROM read_csv_auto('data/clean/country_economics_2024.csv', header=true)
ORDER BY col_index DESC
LIMIT 20;

-- Query 2: Inflation 2024 null disclosure check for expected countries
SELECT
    iso3,
    country_col,
    inflation_2024
FROM read_csv_auto('data/clean/country_economics_2024.csv', header=true)
WHERE iso3 IN ('CUB', 'LBN', 'LKA', 'SYR')
ORDER BY iso3;

-- Query 3: Inflation long-table row counts & year coverage by ISO-3
SELECT
    iso3,
    COUNT(*) AS observations,
    MIN(year) AS min_year,
    MAX(year) AS max_year,
    ROUND(AVG(inflation_rate), 2) AS avg_inflation_rate
FROM read_parquet('data/clean/global_inflation_long.parquet')
GROUP BY iso3
ORDER BY observations DESC
LIMIT 20;

-- Query 4: Economic mart completeness summary (matched vs null inflation_2024)
SELECT
    CASE WHEN inflation_2024 IS NULL THEN 'MISSING_2024_INFLATION' ELSE 'MATCHED_2024_INFLATION' END AS status,
    COUNT(*) AS country_count
FROM read_csv_auto('data/clean/country_economics_2024.csv', header=true)
GROUP BY 1
ORDER BY status;

-- Query 5: Quarantine audit records (including Kosovo check)
SELECT *
FROM read_csv_auto('data/quarantine/*_quarantine.csv', union_by_name=true)
WHERE LOWER(CAST(columns(* EXCLUDE (quarantine_reason)) AS VARCHAR)) LIKE '%kosovo%'
   OR quarantine_reason IS NOT NULL
LIMIT 50;
