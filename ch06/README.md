# Chapter 6: AI Engineering Tools: RAG, Tool Calling and Agents

Listings are named `listing_06_MM.py` to match the book. Captured outputs are in
`output/`. Run them from the repository root, for example
`python ch06/listing_06_06.py`. Install with `pip install -r requirements/ch06.txt`.

Most listings run offline. They use the Kulima Trust Field Guide in
`data/field_guide/` and TF-IDF + SVD embeddings, so they need no downloads or keys.

| Listing | Needs | Notes |
|---|---|---|
| 6.2 Streaming | credentials | Uses the `LLM_*` settings from Chapter 5 |
| 6.10 Reranking | network | Set `RERANK_MODEL` in `.env` to a cross-encoder from Hugging Face, for example `cross-encoder/ms-marco-MiniLM-L6-v2` (about 90 MB) |

Listings import from each other and from Chapter 5 (`listing_05_09.py` for `ChatAPI`
and `StubLLM`), so keep the folders where they are.

Timings in the captured outputs come from the build machine. Yours will differ, and
the HNSW recall at low `efSearch` can change slightly from run to run because FAISS
builds the graph with several threads.

## Serving the MCP server from Listing 6.14

The listing tests the server with an in-process client. To serve it to a desktop
application or another MCP client over standard input and output, replace the last
line with `server.run()` and register the command
`python ch06/listing_06_14.py` (with the full path to your virtual environment's
Python) in the client's MCP settings. Each client documents where those settings live.
