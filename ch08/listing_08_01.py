# Listing 8.1  A document store that handles uploads  (ch08/listing_08_01.py)
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch06"))
from listing_06_05 import Chunk, chunk_pages, load_pages  # noqa: E402
from listing_06_06 import LSAEmbedder, VectorIndex  # noqa: E402


class DocumentStore:
    """Keeps uploaded PDFs on disk and one search index over all of them."""

    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.index, self.empty_pages = None, {}
        self.rebuild()

    def add(self, name, data: bytes):
        """Save an upload. Returns False if the same file is already stored."""
        digest = hashlib.sha256(data).hexdigest()[:12]
        if any(p.stem.endswith(digest) for p in self.folder.glob("*.pdf")):
            return False
        stem = Path(name).stem  # keep letters, digits, - and _ only: a safe file name
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in stem)
        (self.folder / f"{safe[:40]}-{digest}.pdf").write_bytes(data)
        self.rebuild()
        return True

    def rebuild(self):
        """Re-embed everything: simple, and fast for tens of documents."""
        chunks, self.empty_pages = [], {}
        for pdf in sorted(self.folder.glob("*.pdf")):
            pages = load_pages(pdf)
            self.empty_pages[pdf.name] = [n for n, text in pages if not text]
            for c in chunk_pages(pages):
                chunks.append(Chunk(f"{pdf.name}:{c.id}", c.page, c.text))
        texts = [c.text for c in chunks]
        enough = len(texts) > 2  # the embedder needs a few chunks to fit on
        self.index = VectorIndex(chunks, LSAEmbedder(texts)) if enough else None

    def search(self, question, k=5):
        if self.index is None:
            return []
        return self.index.search(question, k)

    @staticmethod
    def source(chunk):
        return chunk.id.split(":")[0]  # the stored file name


if __name__ == "__main__":
    import shutil
    import tempfile
    folder = Path(tempfile.mkdtemp())
    store = DocumentStore(folder)
    guide = (ROOT / "data" / "field_guide" / "kulima_field_guide.pdf").read_bytes()
    print("first upload stored:", store.add("Kulima field guide.pdf", guide))
    print("same file again stored:", store.add("copy of guide.pdf", guide))
    print("files:", [p.name for p in folder.glob("*.pdf")])
    print("pages with no text:", store.empty_pages)
    for chunk, score in store.search("How many maize plants per hectare?", 2):
        print(f"   {score:.2f}  {store.source(chunk)}  page {chunk.page}")
    shutil.rmtree(folder)
