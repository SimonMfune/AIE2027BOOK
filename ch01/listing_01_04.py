# Listing 1.4  A dataclass that validates its inputs  (ch01/listing_01_04.py)
from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    """One indicator value for one country in one year."""

    country: str
    year: int
    value: float

    def __post_init__(self) -> None:
        if len(self.country) != 3 or not self.country.isupper():
            raise ValueError(
                f"country must be a 3-letter ISO code, got {self.country!r}")
        if not 1960 <= self.year <= 2100:
            raise ValueError(f"year out of range: {self.year}")


if __name__ == "__main__":
    print(Observation("ZMB", 2023, 6.2))
    try:
        Observation("Zambia", 2023, 6.2)
    except ValueError as err:
        print(f"Rejected: {err}")
