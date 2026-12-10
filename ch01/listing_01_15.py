# Listing 1.15  Joining indicators to country metadata  (ch01/listing_01_15.py)
import pandas as pd

from listing_01_14 import RECORDS, tidy

# Metadata for the same made-up countries.
META = pd.DataFrame({
    "country": ["AAA", "BBB", "CCC"],
    "region": ["Sub-Saharan Africa", "Sub-Saharan Africa", "South Asia"],
    "income_group": ["Lower middle income", "Low income", "Upper middle income"],
})

latest = (tidy(RECORDS)
          .sort_values("year")
          .drop_duplicates(subset="country", keep="last")  # latest year per country
          .reset_index(drop=True))
table = latest.merge(META, on="country", how="left", validate="one_to_one")
print(table)
print(table.groupby("region")["LIFE"].mean().round(1))
