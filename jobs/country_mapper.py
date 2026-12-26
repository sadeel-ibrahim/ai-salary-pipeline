from pathlib import Path
import pandas as pd
import unicodedata
import pycountry

RAW_DIR = Path("data/raw_local")
CLEAN_DIR = Path("data/clean")
QUARANTINE_DIR = Path("data/quarantine")

CLEAN_DIR.mkdir(parents=True, exist_ok=True)
QUARANTINE_DIR.mkdir(parents=True, exist_ok=True)

MANUAL_ISO3 = {
    "turkiye": "TUR",
    "turkiye, republic of": "TUR",
    "turkey": "TUR",
    "south korea": "KOR",
    "korea, south": "KOR",
    "north korea": "PRK",
    "vietnam": "VNM",
    "viet nam": "VNM",
    "russia": "RUS",
    "russian federation": "RUS",
    "iran": "IRN",
    "iran, islamic republic of": "IRN",
    "venezuela": "VEN",
    "bolivia": "BOL",
    "tanzania": "TZA",
    "moldova": "MDA",
    "laos": "LAO",
    "lao p.d.r.": "LAO",
    "syria": "SYR",
    "brunei": "BRN",
    "hong kong": "HKG",
    "hong kong (china)": "HKG",
    "hong kong sar": "HKG",
    "hong kong sar, china": "HKG",
    "macao": "MAC",
    "macao sar": "MAC",
    "taiwan": "TWN",
    "taiwan province of china": "TWN",
    "palestine": "PSE",
    "west bank and gaza": "PSE",
    "czechia": "CZE",
    "czech republic": "CZE",
    "eswatini": "SWZ",
    "cabo verde": "CPV",
    "north macedonia": "MKD",
    "myanmar": "MMR",
    "ivory coast": "CIV",
    "cote d'ivoire": "CIV",
    "cote divoire": "CIV",
    "dr congo": "COD",
    "democratic republic of the congo": "COD",
    "congo, dem. rep. of the": "COD",
    "congo, democratic republic of the": "COD",
    "republic of the congo": "COG",
    "congo, republic of": "COG",
    "congo, republic of the": "COG",
    "bahamas, the": "BHS",
    "gambia, the": "GMB",
    "china, people's republic of": "CHN",
    "micronesia, fed. states of": "FSM",
    "south sudan, republic of": "SSD",
    "sao tome and principe": "STP",
    "united states": "USA",
    "united kingdom": "GBR",
}

def to_iso3(name: object) -> str | None:
    if pd.isna(name):
        return None
    raw = str(name).strip()
    if not raw:
        return None
    key = unicodedata.normalize("NFKD", raw.lower().replace("’", "'"))
    key = "".join(ch for ch in key if not unicodedata.combining(ch))
    key = " ".join(key.split())
    if key in MANUAL_ISO3:
        return MANUAL_ISO3[key]
    try:
        country = pycountry.countries.lookup(raw)
        return country.alpha_3
    except LookupError:
        return None

def process_dataset(filename: str, country_col: str, prefix: str) -> None:
    path = RAW_DIR / filename
    df = pd.read_csv(path)
    df["iso3"] = df[country_col].apply(to_iso3)

    quarantine = df[df["iso3"].isna()].copy()
    if not quarantine.empty:
        quarantine["quarantine_reason"] = "unmapped_country_iso3"
        quarantine.to_csv(QUARANTINE_DIR / f"{prefix}_quarantine.csv", index=False)

    clean = df[df["iso3"].notna()].copy()
    clean.to_csv(CLEAN_DIR / f"{prefix}_iso3.csv", index=False)

    print(f"[{prefix}] total={len(df)} | clean={len(clean)} | quarantined={len(quarantine)}")
    if not quarantine.empty:
        print("  Quarantined countries:", quarantine[country_col].unique().tolist())

if __name__ == "__main__":
    process_dataset("Cost_of_Living_Index_by_Country_2024.csv", "Country", "cost_of_living_2024")
    process_dataset("global_inflation_data.csv", "country_name", "global_inflation")