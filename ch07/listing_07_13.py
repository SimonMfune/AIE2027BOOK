# Listing 7.13  Redacting personal data before logging  (ch07/listing_07_13.py)
import re

PATTERNS = [  # most specific first
    ("NRC", re.compile(r"\b\d{6}\s?/\s?\d{2}\s?/\s?\d\b")),  # e.g. 123456/78/1
    ("PHONE", re.compile(r"(?<!\d)(?:\+?260|0)[\s-]?[79]\d(?:[\s-]?\d){7}(?!\d)")),
    ("EMAIL", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
]


def redact(text):
    """Replace personal identifiers with labels; return the text and the counts."""
    counts = {}
    for label, pattern in PATTERNS:
        text, n = pattern.subn(f"[{label}]", text)
        if n:
            counts[label] = n
    return text, counts


if __name__ == "__main__":
    messages = [
        "My NRC is 304512/61/1, call me on 0977 123 456 about the maize price.",
        "Farmer at +260 96 555 1234 (nrc 112233 / 44 / 1) asked about armyworm.",
        "Email chanda.m@example.org; my plot is 2.5 ha and I sold 120 bags.",
        "Order 2026/12/08 for 3 bags of seed, total K 1,250.",
    ]
    for message in messages:
        clean, counts = redact(message)
        print(f"{clean}\n   {counts or 'nothing redacted'}")
