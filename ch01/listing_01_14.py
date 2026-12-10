# Listing 1.14  Cleaning indicator records into a tidy table  (ch01/listing_01_14.py)
import pandas as pd

# (indicator, country, year, value) for three made-up countries.
RAW = [
    ("GDP", "AAA", "2023", 1450.5), ("GDP", "AAA", "2022", 1390.0),
    ("GDP", "BBB", "2023", None), ("GDP", "CCC", "2023", 7020.8),
    ("LIFE", "AAA", "2023", 62.1), ("LIFE", "BBB", "2023", 58.4),
    ("LIFE", "CCC", "2023", 70.9),
]
# The same values in the nested format the World Bank API returns.
RECORDS = [{"indicator": {"id": i}, "countryiso3code": c, "date": y, "value": v}
           for i, c, y, v in RAW]


def tidy(records: list[dict]) -> pd.DataFrame:
    """Flatten records into one row per country and year, one column per indicator."""
    df = pd.json_normalize(records)
    df = df.rename(columns={"indicator.id": "indicator", "countryiso3code": "country",
                            "date": "year"})
    df["year"] = df["year"].astype(int)
    df = df.dropna(subset=["value"])
    wide = df.pivot_table(index=["country", "year"], columns="indicator",
                          values="value").reset_index()
    wide.columns.name = None
    return wide


if __name__ == "__main__":
    print(tidy(RECORDS))
