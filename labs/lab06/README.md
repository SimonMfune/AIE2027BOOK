# Lab 6: The Kulima Trust Field Guide Assistant

The brief is in Chapter 6 of the book. In short: build a question-answering service
over `data/field_guide/kulima_field_guide.pdf` that cites its pages and declines
questions the guide cannot answer, with retrieval built twice (plain Python and a
framework), scored on `data/field_guide/questions.jsonl`.

| File | What it is |
|---|---|
| `service.py` | Reference solution. `python labs/lab06/service.py` prints hit rate at 5 and MRR for both retrievers; add `--live` to answer all 30 questions with the model in `.env` |
| `test_service.py` | Acceptance tests with a stub model: `pytest labs/lab06` |

A live run writes `results.csv` (one row per question) and `calls.jsonl` (one line per
model call, from Listing 6.1) in this folder, and stops if it would spend more than
USD 0.50. Try the lab before reading the solution.
