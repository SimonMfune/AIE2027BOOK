"""Lab 6 reference solution: a question-answering service over the field guide.

Run from the repository root:
    python labs/lab06/service.py          # retrieval report, no model needed
    python labs/lab06/service.py --live   # also answers all 30 questions with LLM_*
The live run needs LLM_* settings in .env and writes labs/lab06/results.csv.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ch06"))
from listing_06_01 import LoggedLLM, Rates  # noqa: E402  (also adds ch05 to the path)
from listing_06_06 import build_index  # noqa: E402
from listing_06_09 import QUESTIONS, THRESHOLD, guarded_answer  # noqa: E402
from listing_06_16 import evaluate  # noqa: E402


class LangChainRetriever:
    """Wraps the Listing 6.11 retriever so evaluate() can score it."""

    def __init__(self):
        from listing_06_11 import retriever  # builds the LangChain store on import
        self.retriever = retriever

    def search(self, query, k=5):
        from listing_06_05 import Chunk
        docs = self.retriever.invoke(query)[:k]
        return [(Chunk("", d.metadata["page"], d.page_content), 0.0) for d in docs]


class FieldGuideService:
    def __init__(self, llm, index=None, threshold=THRESHOLD):
        self.index = index or build_index()
        self.llm, self.threshold = llm, threshold

    def ask(self, question):
        return guarded_answer(question, self.index, self.llm, self.threshold)


def retrieval_report():
    answerable = [q for q in QUESTIONS if q["answerable"]]
    index = build_index()
    for name, retriever in [("plain Python", index),
                            ("LangChain", LangChainRetriever())]:
        hit_rate, mrr, _ = evaluate(retriever, answerable)
        print(f"{name:<13} hit rate@5 {hit_rate:.2f}   MRR {mrr:.3f}")
    gated = sum(index.search(q["question"], 1)[0][1] < THRESHOLD
                for q in QUESTIONS if not q["answerable"])
    print(f"Unanswerable questions declined by the threshold alone: {gated} of 5")


def live_run(path=Path(__file__).parent / "results.csv"):
    from dotenv import load_dotenv
    from listing_05_09 import ChatAPI
    load_dotenv(ROOT / ".env")
    llm = LoggedLLM(ChatAPI.from_env("LLM"), Rates(0.30, 2.50),
                    Path(__file__).parent / "calls.jsonl", budget_usd=0.50)
    service, rows = FieldGuideService(llm), []
    for q in QUESTIONS:
        a = service.ask(q["question"])
        correct_page = bool(set(a.cited) & set(q["pages"]))
        rows.append({"id": q["id"], "answerable": q["answerable"],
                     "declined": a.declined, "cited": a.cited,
                     "cites_correct_page": correct_page,
                     "problem": a.problem, "answer": a.text})
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    good = [r for r in rows if r["answerable"]]
    bad = [r for r in rows if not r["answerable"]]
    print(f"Answerable: {sum(r['cites_correct_page'] for r in good)} of {len(good)} "
          f"cite a correct page; {sum(r['declined'] for r in good)} declined")
    print(f"Unanswerable: {sum(r['declined'] for r in bad)} of {len(bad)} declined")
    print(f"Spent USD {llm.spent:.4f}. Details in {path.name}")


if __name__ == "__main__":
    retrieval_report()
    if "--live" in sys.argv:
        live_run()
