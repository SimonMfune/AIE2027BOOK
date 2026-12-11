# Listing 8.3  An evaluation gate for CI  (ch08/listing_08_03.py)
import json
import sys
import tempfile

from listing_08_01 import ROOT, DocumentStore

THRESHOLD = 0.55  # the app declines below this similarity (Listing 8.2 imports it)
TARGETS = {"hit_rate_at_5": 0.90, "mrr": 0.80,
           "unanswerable_declined": 0.80, "answerable_declined_max": 0.05}


def evaluate(store, questions):
    ranks, declined_bad, declined_good = [], 0, 0
    for q in questions:
        hits = store.search(q["question"], 5)
        weak = not hits or hits[0][1] < THRESHOLD
        if not q["answerable"]:
            declined_bad += weak
            continue
        declined_good += weak
        pages = [chunk.page for chunk, _ in hits]
        ranks.append(next((r for r, p in enumerate(pages, 1) if p in q["pages"]), 0))
    n_good, n_bad = len(ranks), len(questions) - len(ranks)
    return {"hit_rate_at_5": sum(r > 0 for r in ranks) / n_good,
            "mrr": sum(1 / r for r in ranks if r) / n_good,
            "unanswerable_declined": declined_bad / n_bad,
            "answerable_declined_max": declined_good / n_good}


if __name__ == "__main__":
    guide = ROOT / "data" / "field_guide"
    questions = [json.loads(line) for line in open(guide / "questions.jsonl")]
    store = DocumentStore(tempfile.mkdtemp())
    store.add("guide.pdf", (guide / "kulima_field_guide.pdf").read_bytes())
    results, failed = evaluate(store, questions), []
    for name, value in results.items():
        target = TARGETS[name]
        ok = value <= target if name.endswith("_max") else value >= target
        failed += [] if ok else [name]
        verdict = "ok" if ok else "FAIL"
        print(f"{name:<24} {value:.3f}  target {target:.2f}  {verdict}")
    sys.exit(1 if failed else 0)  # a non-zero exit code fails the CI job
