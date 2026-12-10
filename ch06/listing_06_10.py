# Listing 6.10  Reranking candidates with a cross-encoder  (ch06/listing_06_10.py)
# requires: network
# Downloads the model named by RERANK_MODEL in .env on first use.
from dotenv import load_dotenv
from sentence_transformers import CrossEncoder

from listing_06_01 import ROOT  # also puts ch05 on the import path
from listing_05_09 import setting
from listing_06_06 import build_index
from listing_06_08 import HybridIndex
from listing_06_09 import QUESTIONS


class Reranked:
    """Fetch many candidates cheaply, then let a slower model order the best few."""

    def __init__(self, index, model, candidates=20):
        self.index, self.model, self.candidates = index, model, candidates
        self.chunks = index.chunks

    def search(self, query, k=5):
        pool = [chunk for chunk, _ in self.index.search(query, self.candidates)]
        scores = self.model.predict([(query, chunk.text) for chunk in pool])
        order = sorted(range(len(pool)), key=lambda i: -scores[i])[:k]
        return [(pool[i], float(scores[i])) for i in order]


def mrr(index, questions, k=5):
    total = 0.0
    for q in questions:
        pages = [chunk.page for chunk, _ in index.search(q["question"], k)]
        rank = next((r for r, p in enumerate(pages, 1) if p in q["pages"]), None)
        total += 1 / rank if rank else 0.0
    return total / len(questions)


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    hybrid = HybridIndex(build_index())
    reranked = Reranked(hybrid, CrossEncoder(setting("RERANK_MODEL")))
    answerable = [q for q in QUESTIONS if q["answerable"]]
    print(f"MRR, hybrid:           {mrr(hybrid, answerable):.3f}")
    print(f"MRR, hybrid + rerank:  {mrr(reranked, answerable):.3f}")
    question = "My maize has small holes and sawdust in the funnel"
    for chunk, score in reranked.search(question, 3):
        print(f"   {score:6.2f}  page {chunk.page:>2}  {chunk.text[:50]}...")
