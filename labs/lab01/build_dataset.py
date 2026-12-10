"""Build data/wb_indicators.csv from the World Bank Indicators API.

Run once, from the repository root, on a machine with internet access:

    python labs/lab01/build_dataset.py

It saves the cleaned table used by Lab 3, and the raw API responses in
labs/lab01/fixtures/ so the lab's tests can run offline afterwards. It needs
no API key. Running it again reuses the saved responses.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
FIXTURES = Path(__file__).parent / "fixtures"
OUT = ROOT / "data" / "wb_indicators.csv"
BASE = "https://api.worldbank.org/v2"
INDICATORS = {
    "NY.GDP.PCAP.CD": "gdp_per_person_usd",
    "SP.DYN.LE00.IN": "life_expectancy",
    "SP.POP.TOTL": "population",
    "EG.ELC.ACCS.ZS": "electricity_access_pct",
    "IT.NET.USER.ZS": "internet_users_pct",
}


def get_all_pages(path: str, params: dict, name: str) -> list[dict]:
    """Fetch every page of a query, saving each page to the fixtures folder."""
    FIXTURES.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    page = 1
    while True:
        cache = FIXTURES / f"{name}_page{page}.json"
        if cache.exists():
            data = json.loads(cache.read_text(encoding="utf-8"))
        else:
            for attempt in range(4):
                try:
                    response = requests.get(f"{BASE}/{path}", timeout=30,
                                            params={**params, "format": "json",
                                                    "page": page})
                    response.raise_for_status()
                    data = response.json()
                    break
                except (requests.ConnectionError, requests.Timeout):
                    if attempt == 3:
                        raise
                    time.sleep(2 ** attempt)
            if not (isinstance(data, list) and len(data) == 2):
                raise ValueError(f"Unexpected response for {name}: {data}")
            cache.write_text(json.dumps(data), encoding="utf-8")
        meta, rows = data
        records.extend(rows or [])
        print(f"{name}: page {page} of {meta['pages']}")
        if page >= int(meta["pages"]):
            return records
        page += 1


def main() -> None:
    countries = get_all_pages("country", {"per_page": 400}, "countries")
    meta = pd.DataFrame([{
        "country": c["id"], "name": c["name"].strip(),
        "region": c["region"]["value"].strip(),
        "income_group": c["incomeLevel"]["value"].strip(),
    } for c in countries if c["region"]["value"].strip() != "Aggregates"])

    table = meta
    for code, column in INDICATORS.items():
        rows = get_all_pages(f"country/all/indicator/{code}",
                             {"mrnev": 1, "per_page": 1000}, code.replace(".", "_"))
        values = pd.DataFrame([{
            "country": r["countryiso3code"], column: r["value"],
            f"{column}_year": int(r["date"]),
        } for r in rows if r["countryiso3code"] and r["value"] is not None])
        values = values.drop_duplicates(subset="country", keep="first")
        table = table.merge(values, on="country", how="left", validate="one_to_one")
        table[f"{column}_year"] = table[f"{column}_year"].astype("Int64")

    OUT.parent.mkdir(exist_ok=True)
    table.to_csv(OUT, index=False)
    print(f"Saved {len(table)} countries and {table.shape[1]} columns to {OUT}")
    print(table["income_group"].value_counts().to_string())
    print("Missing values per column:")
    print(table.isna().sum().to_string())


if __name__ == "__main__":
    main()
