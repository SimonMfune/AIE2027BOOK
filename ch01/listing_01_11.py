# Listing 1.11  Fetching several indicators at once  (ch01/listing_01_11.py)
# requires: network
import asyncio

import httpx

BASE = "https://api.worldbank.org/v2/country/ZMB/indicator/{code}"
INDICATORS = {
    "NY.GDP.PCAP.CD": "GDP per person (current US$)",
    "SP.POP.TOTL": "Population",
    "SP.DYN.LE00.IN": "Life expectancy at birth (years)",
}


async def latest(client: httpx.AsyncClient, code: str) -> tuple[str, str, float]:
    """Return (code, year, value) for the most recent non-empty value."""
    params = {"format": "json", "mrnev": 1}
    response = await client.get(BASE.format(code=code), params=params)
    response.raise_for_status()
    _, records = response.json()
    return code, records[0]["date"], records[0]["value"]


async def main() -> None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        results = await asyncio.gather(*(latest(client, code) for code in INDICATORS))
    for code, year, value in results:
        print(f"{INDICATORS[code]}: {value:,.1f} ({year})")


if __name__ == "__main__":
    asyncio.run(main())
