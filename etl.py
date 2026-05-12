import requests
import pandas as pd
import sqlite3
import logging
from datetime import datetime
import os

# ERROR CORREGIDO: faltaba el paréntesis de cierre ")" en basicConfig
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

DB_PATH = os.environ.get("DB_PATH", "data/countries.db")
API_URL = "https://restcountries.com/v3.1/all?fields=name,population,area,region,subregion,currencies,languages"

def extract() -> list:
    log.info("EXTRACT: Fetching data from REST Countries API...")
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    raw = response.json()
    log.info(f"EXTRACT: {len(raw)} countries fetched.")
    return raw

def transform(raw: list) -> pd.DataFrame:
    log.info("TRANSFORM: Cleaning and structuring data...")
    records = []
    for c in raw:
        try:
            records.append({
                "name": c["name"]["common"],
                "official_name": c["name"]["official"],
                "population": c.get("population", 0),
                "area_km2": c.get("area", 0),
                "region": c.get("region", "Unknown"),
                "subregion": c.get("subregion", "Unknown"),
                "currency": ", ".join(c.get("currencies", {}).keys()),
                "languages": ", ".join(c.get("languages", {}).values()),
                "population_density": round(c.get("population", 0) / c.get("area", 1), 2) if c.get("area") else 0,
                "loaded_at": datetime.utcnow().isoformat(),
            })
        except Exception as e:
            log.warning(f"Skipping country due to error: {e}")

    df = pd.DataFrame(records)
    df = df[df["population"] > 0]
    df = df.dropna(subset=["name", "region"])
    log.info(f"TRANSFORM: {len(df)} valid rows after cleaning.")
    return df

def load(df: pd.DataFrame):
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    log.info(f"LOAD: Writing {len(df)} rows to SQLite → {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("countries", conn, if_exists="replace", index=False)
    conn.close()
    log.info("LOAD: Done. Table 'countries' created/replaced.")

def run_quality_checks(df: pd.DataFrame):
    log.info("QUALITY: Running data quality checks...")
    assert df["name"].nunique() == len(df), "Duplicate country names found!"
    assert (df["population"] >= 0).all(), "Negative population values!"
    assert df["region"].notna().all(), "Null regions found!"
    log.info(f"QUALITY: All checks passed. Shape={df.shape}")
    log.info(f"QUALITY: Regions → {df['region'].value_counts().to_dict()}")

if __name__ == "__main__":
    raw = extract()
    df = transform(raw)
    run_quality_checks(df)
    load(df)
    log.info("Pipeline completed successfully.")
