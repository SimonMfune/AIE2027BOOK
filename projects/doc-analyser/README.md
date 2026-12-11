# Project 2: Document analyser

Extracts fields from 30 fictional supplier invoices and insurance claim forms,
accepts only fields that pass every check, and sends the rest to a person.
Built in Section 8.3 of the book.

- Data: `data/documents/` (`make_documents.py` rebuilds it; `labels.jsonl` holds
  the correct values). All companies, people and numbers are invented.
- Schemas and checks: `ch08/listing_08_04.py`
- Rules extractor and review queue: `ch08/listing_08_05.py` (offline)
- Model extractor checked against the rules: `ch08/listing_08_06.py` (needs `LLM_*`)

The review queue is written to `ch08/output/review_queue.jsonl`. A small review
screen is a good stretch goal: show each queued field beside the document and
record the person's correction, which becomes new labelled data.
