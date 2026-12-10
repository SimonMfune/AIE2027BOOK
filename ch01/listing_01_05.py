# Listing 1.5  Composing a text cleaner from small steps  (ch01/listing_01_05.py)
import string
from collections.abc import Callable

Step = Callable[[str], str]


class TextCleaner:
    """Apply a list of small cleaning steps, in order."""

    def __init__(self, steps: list[Step]) -> None:
        self.steps = steps

    def __call__(self, text: str) -> str:
        for step in self.steps:
            text = step(text)
        return text


def squeeze_spaces(text: str) -> str:
    """Replace runs of whitespace with a single space."""
    return " ".join(text.split())


def drop_punctuation(text: str) -> str:
    """Remove ASCII punctuation characters."""
    return text.translate(str.maketrans("", "", string.punctuation))


if __name__ == "__main__":
    basic = TextCleaner([squeeze_spaces, str.lower])
    strict = TextCleaner([squeeze_spaces, str.lower, drop_punctuation])
    raw = "  Maize PRICES rose,   again!  "
    print(repr(basic(raw)))
    print(repr(strict(raw)))
