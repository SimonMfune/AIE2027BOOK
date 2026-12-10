# Listing 6.16  Measuring retrieval with hit rate and MRR  (ch06/listing_06_16.py)
from listing_06_06 import build_index
from listing_06_08 import HybridIndex
from listing_06_09 import QUESTIONS


def first_hit(index, question, k=5):
    """Rank (1 to k) of the first chunk from a correct page, or None."""
    pages = [chunk.page for chunk, _ in index.search(question["question"], k)]
    return next((r for r, p in enumerate(pages, 1) if p in question["pages"]), None)


def evaluate(index, questions, k=5):
    ranks = {q["id"]: first_hit(index, q, k) for q in questions}
    hit_rate = sum(r is not None for r in ranks.values()) / len(ranks)
    mrr = sum(1 / r for r in ranks.values() if r) / len(ranks)
    return hit_rate, mrr, ranks


if __name__ == "__main__":
    answerable = [q for q in QUESTIONS if q["answerable"]]
    configs = {"vector, 80-word chunks": build_index(80, 20),
               "hybrid, 80-word chunks": HybridIndex(build_index(80, 20)),
               "vector, 200-word chunks": build_index(200, 0)}
    results = {}
    for name, index in configs.items():
        hit_rate, mrr, ranks = evaluate(index, answerable)
        results[name] = ranks
        print(f"{name:<24} hit rate@5 {hit_rate:.2f}   MRR {mrr:.3f}")
    before = results["vector, 80-word chunks"]
    after = results["hybrid, 80-word chunks"]
    changed = [(q, before[q], after[q]) for q in before if before[q] != after[q]]
    print("\nRank of first correct page, vector -> hybrid:")
    for q, b, a in changed:
        print(f"   {q}: {b} -> {a}")
    print("Never found by any:", [q for q in before
                                  if all(r[q] is None for r in results.values())])
