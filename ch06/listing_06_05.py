# Listing 6.5  Loading a PDF and cutting it into chunks  (ch06/listing_06_05.py)
import textwrap
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "data" / "field_guide" / "kulima_field_guide.pdf"
FOOTER = "Kulima Trust Field Guide"


@dataclass
class Chunk:
    id: str
    page: int  # 1-based, as printed on the page
    text: str


def load_pages(path=GUIDE):
    """Return (page number, text) pairs, with the repeated footer removed."""
    pages = []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        lines = (page.extract_text() or "").splitlines()
        lines = [ln for ln in lines if not ln.startswith(FOOTER)]
        pages.append((number, " ".join(lines).strip()))
    return pages


def chunk_pages(pages, size=80, overlap=20):
    """Cut each page into windows of `size` words that overlap by `overlap`."""
    chunks = []
    for number, text in pages:
        words = text.split()
        step = size - overlap
        for n, start in enumerate(range(0, max(len(words) - overlap, 1), step)):
            piece = " ".join(words[start:start + size])
            if piece:
                chunks.append(Chunk(f"p{number}-{n}", number, piece))
    return chunks


if __name__ == "__main__":
    pages = load_pages()
    empty = [n for n, text in pages if not text]
    print(f"{len(pages)} pages; pages with no text: {empty}")
    for size, overlap in [(40, 10), (80, 20), (200, 0)]:
        chunks = chunk_pages(pages, size, overlap)
        print(f"size {size:>3}, overlap {overlap:>2}: {len(chunks):>3} chunks")
    chunks = chunk_pages(pages)
    print(textwrap.fill(str(chunks[20]), 80))
