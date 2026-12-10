# Chapter 5: Generative AI and Large Language Models

Listings are named `listing_05_MM.py` to match the book. Captured outputs are in `output/`.
Install `requirements/ch05.txt`, then copy `.env.example` to `.env` at the repository root.

## Listings that need a model or a download

| Listing | Needs | Settings in .env |
| --- | --- | --- |
| 5.2 | Internet, to download a tokeniser from Hugging Face | `TOKENIZER_MODEL` |
| 5.5 | Internet, to download an embedding model from Hugging Face | `EMBED_MODEL` |
| 5.10 | A hosted model with an OpenAI-compatible API, and an API key | `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY` |
| 5.12 | A local model server with an OpenAI-compatible API | `LOCAL_BASE_URL`, `LOCAL_MODEL` |

The test runner skips these. To test the code without any model, start the fake server in
one terminal with `python tests/fake_llm_server.py`, then point `LLM_BASE_URL` or
`LOCAL_BASE_URL` at `http://127.0.0.1:8765/v1` and set the model name to `fake`.

## Hosted providers

Any provider that accepts the chat-completions format works by changing `.env` only.
Two that the book was tested with:

| Provider | `LLM_BASE_URL` | Key from | Notes |
| --- | --- | --- | --- |
| OpenAI | `https://api.openai.com/v1` | platform.openai.com | Prepaid credit needed. Some models accept only their default temperature. |
| Google Gemini API | `https://generativelanguage.googleapis.com/v1beta/openai/` | aistudio.google.com | Free tier with low rate limits; free-tier content is used to improve Google's products, so send only fictional data such as this book's claims. |

Set `LLM_MODEL` to a model name from the provider's current model list, and
`LLM_REASONING_EFFORT` to `low` for models that reason before answering.

## Running a model locally

These free tools download open-weight models and serve them through an OpenAI-compatible
API. Check each tool's own site for installation instructions and supported systems.

- Ollama: ollama.com. Default address `http://localhost:11434/v1`.
- LM Studio: lmstudio.ai. Default address `http://localhost:1234/v1`.
- llama.cpp's `llama-server`: github.com/ggml-org/llama.cpp. Default address `http://localhost:8080/v1`.

Read each model's licence before using it for anything beyond learning.

## Other files

`make_charts.py` redraws Figures 5.2 and 5.4. The Prompt Lab script is
`prompts/p5_1_prompt_lab.py`.
