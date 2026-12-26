from pathlib import Path
import pandas as pd
import duckdb

CLEAN_DIR = Path("data/clean")
inf = pd.read_csv(CLEAN_DIR / "global_inflation_iso3.csv")

id_cols = [c for c in ["iso3", "country_name", "indicator_name"] if c in inf.columns]
year_cols = [c for c in inf.columns if str(c).isdigit()]

long_df = inf.melt(
    id_vars=id_cols,
    value_vars=year_cols,
    var_name="year",
    value_name="inflation_rate",
)
long_df["year"] = long_df["year"].astype(int)
long_df["inflation_rate"] = pd.to_numeric(long_df["inflation_rate"], errors="coerce")
long_df = long_df.dropna(subset=["inflation_rate"]).sort_values(["iso3", "year"])

col_df = pd.read_csv(CLEAN_DIR / "cost_of_living_2024_iso3.csv")

long_path = CLEAN_DIR / "global_inflation_long.parquet"
col_path = CLEAN_DIR / "cost_of_living_2024.parquet"

con = duckdb.connect(str(CLEAN_DIR / "economic_clean.duckdb"))
con.register("long_df_view", long_df)
con.register("col_df_view", col_df)

con.execute("COPY long_df_view TO ? (FORMAT PARQUET)", [str(long_path)])
con.execute("COPY col_df_view TO ? (FORMAT PARQUET)", [str(col_path)])

con.execute("CREATE OR REPLACE TABLE inflation_long AS SELECT * FROM read_parquet(?)", [str(long_path)])
con.execute("CREATE OR REPLACE TABLE cost_of_living_2024 AS SELECT * FROM read_parquet(?)", [str(col_path)])

joined = con.execute("""
    SELECT
        c.iso3,
        c.Country AS country_col,
        c."Cost of Living Index" AS col_index,
        c."Local Purchasing Power Index" AS purchasing_power,
        i.inflation_rate AS inflation_2024
    FROM cost_of_living_2024 c
    LEFT JOIN inflation_long i
        ON c.iso3 = i.iso3 AND i.year = 2024
    ORDER BY c.iso3
""").df()

joined.to_csv(CLEAN_DIR / "country_economics_2024.csv", index=False)
print("LONG rows:", len(long_df), "| JOINED 2024 rows:", len(joined), "| matched 2024 inflation:", joined["inflation_2024"].notna().sum())
