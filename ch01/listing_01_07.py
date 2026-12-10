# Listing 1.7  Testing the Observation class with pytest  (ch01/listing_01_07.py)
import pytest

from listing_01_04 import Observation


def test_valid_observation() -> None:
    obs = Observation("ZMB", 2023, 6.2)
    assert obs.year == 2023


def test_rejects_country_name() -> None:
    with pytest.raises(ValueError, match="3-letter"):
        Observation("Zambia", 2023, 6.2)


@pytest.mark.parametrize("year", [1959, 2101])
def test_rejects_year_out_of_range(year: int) -> None:
    with pytest.raises(ValueError, match="year"):
        Observation("ZMB", year, 6.2)


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider"]))
