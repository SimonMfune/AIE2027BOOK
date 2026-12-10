# Listing 1.10  Paging through results with a disk cache  (ch01/listing_01_10.py)
import hashlib
import json
import shutil
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

CACHE_DIR = Path(tempfile.gettempdir()) / "wb_cache"
Page = tuple[dict, list[dict]]


def cached(key: str, fetch: Callable[[], Any]) -> Any:
    """Return the saved result for key, or call fetch and save what it returns."""
    CACHE_DIR.mkdir(exist_ok=True)
    path = CACHE_DIR / (hashlib.sha256(key.encode()).hexdigest()[:16] + ".json")
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    result = fetch()
    path.write_text(json.dumps(result), encoding="utf-8")
    return result


def fetch_all(fetch_page: Callable[[int], Page], key: str) -> list[dict]:
    """Collect the records from every page, using the cache where possible."""
    records: list[dict] = []
    page = 1
    while True:
        # p=page binds the current page now, not when the lambda is called.
        meta, rows = cached(f"{key}:page={page}", lambda p=page: fetch_page(p))
        records.extend(rows)
        if page >= int(meta["pages"]):
            return records
        page += 1


def fake_page(page: int) -> Page:
    """Stand in for the API: 7 records, 3 per page."""
    print(f"  fetching page {page}")
    all_rows = [{"date": str(2024 - i), "value": i} for i in range(7)]
    return {"page": page, "pages": 3}, all_rows[(page - 1) * 3: page * 3]


if __name__ == "__main__":
    shutil.rmtree(CACHE_DIR, ignore_errors=True)  # start from an empty cache
    print("First run:")
    print(f"  {len(fetch_all(fake_page, 'demo'))} records")
    print("Second run:")
    print(f"  {len(fetch_all(fake_page, 'demo'))} records")
