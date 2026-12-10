# Listing 1.9  Retrying with exponential backoff  (ch01/listing_01_09.py)
import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")


def retry(func: Callable[[], T], attempts: int = 4, base_delay: float = 0.5,
          retry_on: tuple[type[Exception], ...] = (ConnectionError, TimeoutError),
          sleep: Callable[[float], None] = time.sleep) -> T:
    """Call func, retrying on the given errors with doubling delays."""
    for attempt in range(1, attempts + 1):
        try:
            return func()
        except retry_on as err:
            if attempt == attempts:
                raise
            delay = base_delay * 2 ** (attempt - 1)
            print(f"Attempt {attempt} failed ({err}); retrying in {delay:.1f} s")
            sleep(delay)
    raise RuntimeError("unreachable")


class FlakyService:
    """A fake service that fails a set number of times before it answers."""

    def __init__(self, failures: int) -> None:
        self.failures = failures

    def get(self) -> str:
        if self.failures > 0:
            self.failures -= 1
            raise ConnectionError("connection reset")
        return "200 OK"


if __name__ == "__main__":
    no_wait = lambda seconds: None  # skip real waiting in the demonstration
    print(retry(FlakyService(failures=2).get, sleep=no_wait))
    try:
        retry(FlakyService(failures=5).get, sleep=no_wait)
    except ConnectionError:
        print("Gave up after 4 attempts")
