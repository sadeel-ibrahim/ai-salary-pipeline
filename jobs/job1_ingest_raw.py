
from pathlib import Path
from datetime import datetime, timezone
import uuid
import shutil
import pandas as pd
import requests
import json

# Project paths
ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "data" / "raw_local"
RAW_DIR = ROOT / "data" / "raw"

# Batch metadata
timestamp = datetime.now(timezone.utc)
ingest_date = timestamp.strftime("%Y-%m-%d")
batch_id = str(uuid.uuid4())

# Data sources
sources = {
    "salaries": "ds_salaries.csv",
    "cost_of_living": "Cost_of_Living_Index_by_Country_2024.csv",
    "inflation": "global_inflation_data.csv"
}

def ingest_csv(source_name, file_name):
    source_path = SOURCE_DIR / file_name

    if not source_path.exists():
        raise FileNotFoundError(source_path)

    output_dir = (
        RAW_DIR / source_name /
        f"ingest_date={ingest_date}"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    # Preserve the original file
    shutil.copy2(source_path, output_dir / file_name)

    # Read data and add metadata
    df = pd.read_csv(source_path)

    df["source_file_name"] = file_name
    df["ingestion_timestamp"] = timestamp.isoformat()
    df["batch_id"] = batch_id

    # Save data with metadata
    output_path = output_dir / "data_with_metadata.csv"
    df.to_csv(output_path, index=False)

    print(f"[SUCCESS] {source_name}")
    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")
    print(f"Output: {output_path}")
    print("-" * 50)


def ingest_world_bank():
    url = (
        "https://api.worldbank.org/v2/country/all/"
        "indicator/FP.CPI.TOTL.ZG"
    )

    params = {
        "format": "json",
        "date": "2020:2024",
        "per_page": 20000
    }

    response = requests.get(
        url, params=params, timeout=60
    )
    response.raise_for_status()

    data = response.json()

    output_dir = (
        RAW_DIR / "world_bank_inflation" /
        f"ingest_date={ingest_date}"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "world_bank_inflation.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    records = data[1] or []

    metadata_records = [
        {
            **record,
            "source_file_name": "world_bank_inflation.json",
            "ingestion_timestamp": timestamp.isoformat(),
            "batch_id": batch_id
        }
        for record in records
    ]

    with open(
        output_dir / "data_with_metadata.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(metadata_records, f, indent=2)

    print("[SUCCESS] World Bank API")
    print(f"Records: {len(records)}")
    print(f"Output: {output_path}")
    print("-" * 50)

if __name__ == "__main__":
    print("Starting Job 1: Data Ingestion")
    print(f"Batch ID: {batch_id}")

    for source_name, file_name in sources.items():
        ingest_csv(source_name, file_name)

    ingest_world_bank()

    print("Job 1 completed successfully.")
