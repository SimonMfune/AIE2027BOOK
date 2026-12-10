# Listing 1.8  Fetching one page from the World Bank API  (ch01/listing_01_08.py)
# requires: network
import requests

URL = "https://api.worldbank.org/v2/country/ZMB/indicator/NY.GDP.PCAP.CD"


def fetch_page(url: str, page: int = 1, per_page: int = 50,
               timeout: float = 10.0) -> tuple[dict, list[dict]]:
    """Return (metadata, records) for one page of an indicator query."""
    params = {"format": "json", "page": page, "per_page": per_page}
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()  # turn 4xx and 5xx status codes into exceptions
    data = response.json()
    # The API reports some errors as a normal response with a message in it.
    if not (isinstance(data, list) and len(data) == 2):
        raise ValueError(f"Unexpected response: {data}")
    meta, records = data
    return meta, records


if __name__ == "__main__":
    meta, records = fetch_page(URL, per_page=5)
    print(f"{meta['total']} records across {meta['pages']} pages")
    for record in records:
        print(record["date"], record["value"])
