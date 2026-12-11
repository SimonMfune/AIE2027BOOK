# Project 1: Chat with your PDFs

Upload PDFs, ask questions, get answers that cite the page they came from, or a
plain "NOT IN DOCUMENTS". Built in Section 8.2 of the book.

| File | What it is |
|---|---|
| `app.py` | The Streamlit interface (Listing 8.2) |
| `test_app.py` | Runs the interface headless with a stub model: `pytest projects/pdf-chat` |
| `Dockerfile` | The container image, same pattern as Listing 7.4 |
| `.streamlit/config.toml` | Serves `static/` so citations can open a PDF at a page |

The document store is `ch08/listing_08_01.py`; the evaluation gate that runs in CI
is `ch08/listing_08_03.py`.

## Run it

1. Set the `LLM_*` settings in `.env` (Chapter 5).
2. From the repository root: `streamlit run projects/pdf-chat/app.py`
3. Open `http://localhost:8501`, upload a PDF and ask a question.

With Docker: `docker build -f projects/pdf-chat/Dockerfile -t pdf-chat .` then
`docker run --rm -p 8501:8501 --env-file .env pdf-chat`.

## Limits you should state in your write-up

- One shared store for everyone who uses the app. For several users, keep one
  folder per user or per session.
- Scanned pages are reported but not read; add OCR to include them.
- The similarity threshold (0.55) was tuned on the field guide's test set. Tune it
  again on questions about your own documents.
