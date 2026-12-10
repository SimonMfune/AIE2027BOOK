# Listing 6.9  Declining when the best match is weak  (ch06/listing_06_09.py)
import json
from pathlib import Path

from listing_06_06 import build_index
from listing_06_07 import Answer, answer

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = [json.loads(line) for line in open(
    ROOT / "data" / "field_guide" / "questions.jsonl", encoding="utf-8")]
THRESHOLD = 0.55  # chosen on this test set for 80-word chunks; retune if they change


def guarded_answer(question, index, llm, threshold=THRESHOLD, k=5):
    """Skip the model, and its cost, when nothing in the guide looks relevant."""
    best = index.search(question, 1)[0][1]
    if best < threshold:
        return Answer("NOT IN GUIDE", declined=True,
                      problem=f"best match {best:.2f} below {threshold}")
    return answer(question, index, llm, k)


if __name__ == "__main__":
    index = build_index()
    for threshold in (0.45, 0.55, 0.65):
        declined_bad = declined_good = 0
        for q in QUESTIONS:
            weak = index.search(q["question"], 1)[0][1] < threshold
            if q["answerable"]:
                declined_good += weak
            else:
                declined_bad += weak
        print(f"threshold {threshold:.2f}: declines {declined_bad} of 5 unanswerable,"
              f" {declined_good} of 25 answerable")
    for q in QUESTIONS[25:]:
        chunk, score = index.search(q["question"], 1)[0]
        print(f"{q['id']}  {score:.2f}  page {chunk.page:>2}  {q['question']}")
