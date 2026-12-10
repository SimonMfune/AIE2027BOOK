# Listing 6.8  Hybrid search with reciprocal rank fusion  (ch06/listing_06_08.py)
import re

import numpy as np
from rank_bm25 import BM25Okapi

from listing_06_06 import build_index


def words(text):
    return re.findall(r"[a-z0-9]+(?:[.,][0-9]+)?", text.lower())  # keeps 13.5, 50,000


class HybridIndex:
    """Runs keyword (BM25) and vector search, then fuses the two rankings."""

    def __init__(self, vector_index, k_rrf=60):
        self.vector, self.k_rrf = vector_index, k_rrf
        self.chunks = vector_index.chunks
        self.bm25 = BM25Okapi([words(c.text) for c in self.chunks])

    def keyword_ranking(self, query):
        scores = self.bm25.get_scores(words(query))
        return [i for i in np.argsort(-scores) if scores[i] > 0]  # matches only

    def vector_ranking(self, query):
        scores = self.vector.vectors @ self.vector.embed([query])[0]
        return list(np.argsort(-scores))

    def search(self, query, k=5):
        fused = {}
        for ranking in (self.keyword_ranking(query), self.vector_ranking(query)):
            for rank, i in enumerate(ranking, start=1):
                fused[i] = fused.get(i, 0.0) + 1 / (self.k_rrf + rank)
        best = sorted(fused, key=fused.get, reverse=True)[:k]
        return [(self.chunks[i], fused[i]) for i in best]


if __name__ == "__main__":
    hybrid = HybridIndex(build_index())
    query = "inverted Y marking"
    top = lambda ranking: [hybrid.chunks[i].page for i in ranking[:5]]  # noqa: E731
    print(f"{query}\n   keyword pages: {top(hybrid.keyword_ranking(query))}")
    print(f"   vector pages:  {top(hybrid.vector_ranking(query))}")
    print(f"   fused pages:   {[c.page for c, _ in hybrid.search(query)]}")
