# Listing 7.12  Caching embeddings on disk  (ch07/listing_07_12.py)
import hashlib
import sqlite3
import time
from pathlib import Path

import numpy as np


class EmbeddingCache:
    """Remembers each text's embedding, so the same text is never paid for twice."""

    def __init__(self, embed, model_name, path):
        self.embed, self.model = embed, model_name
        self.db = sqlite3.connect(path)
        self.db.execute("CREATE TABLE IF NOT EXISTS cache (key TEXT PRIMARY KEY, "
                        "vector BLOB)")
        self.hits = self.misses = 0

    def key(self, text):  # the model is part of the key: new model, new vectors
        return hashlib.sha256(f"{self.model}\n{text}".encode()).hexdigest()

    def __call__(self, texts):
        keys = [self.key(t) for t in texts]
        marks = ",".join("?" * len(keys))  # one ? per key: values are never pasted in
        found = dict(self.db.execute(
            f"SELECT key, vector FROM cache WHERE key IN ({marks})", keys).fetchall())
        missing = [t for t, k in zip(texts, keys) if k not in found]
        if missing:  # one batched call for everything not yet cached
            for text, vector in zip(missing, self.embed(missing)):
                blob = np.asarray(vector, dtype="float32").tobytes()
                found[self.key(text)] = blob
                self.db.execute("INSERT OR REPLACE INTO cache VALUES (?, ?)",
                                (self.key(text), blob))
            self.db.commit()
        self.hits += len(texts) - len(missing)
        self.misses += len(missing)
        return np.stack([np.frombuffer(found[k], dtype="float32") for k in keys])


def slow_embed(texts):  # stands in for a paid API: 50 ms per call
    time.sleep(0.05)
    return [np.full(4, len(t), dtype="float32") for t in texts]


if __name__ == "__main__":
    path = Path(__file__).parent / "output" / "embeddings.sqlite"
    path.unlink(missing_ok=True)
    cache = EmbeddingCache(slow_embed, "demo-embedder", path)
    questions = ["How far apart is maize planted?", "When do I top dress?"] * 3
    for label in ("first run", "second run"):
        start = time.perf_counter()
        for q in questions:
            cache([q])
        print(f"{label}: {time.perf_counter() - start:.2f} s; "
              f"total so far: {cache.hits} hits, {cache.misses} misses")
