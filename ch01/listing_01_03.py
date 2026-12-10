# Listing 1.3  Streaming a large CSV file with a generator  (ch01/listing_01_03.py)
import csv
import tempfile
from collections.abc import Iterator
from pathlib import Path


def read_rows(path: Path) -> Iterator[dict[str, str]]:
    """Yield one row at a time as a dictionary, without loading the whole file."""
    with path.open(newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


if __name__ == "__main__":
    # Build a sample file with 200,000 rows so the listing runs on its own.
    path = Path(tempfile.gettempdir()) / "sales.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["district", "kg"])
        for i in range(200_000):
            writer.writerow([("Lusaka", "Chipata", "Kasama")[i % 3], i % 50])

    rows = read_rows(path)
    print(type(rows).__name__)
    print(next(rows))
    total_kg = sum(int(row["kg"]) for row in read_rows(path))
    print(f"Total: {total_kg:,} kg")
