# Listing 6.2  Streaming a reply as it is generated  (ch06/listing_06_02.py)
# requires: credentials
import json
import sys
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch05"))
from listing_05_09 import setting  # noqa: E402


def stream(base_url, model, api_key, user):
    """Yield pieces of text as the server sends them (server-sent events)."""
    body = {"model": model, "stream": True,
            "messages": [{"role": "user", "content": user}]}
    headers = {"Authorization": f"Bearer {api_key}"}
    url = base_url.rstrip("/") + "/chat/completions"
    with httpx.stream("POST", url, json=body, headers=headers, timeout=120) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line.startswith("data: "):
                continue  # blank lines separate events
            data = line[len("data: "):]
            if data == "[DONE]":
                break
            choices = json.loads(data).get("choices") or [{}]
            piece = choices[0].get("delta", {}).get("content")
            if piece:
                yield piece


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    question = "In three sentences, why do farmers dry maize before storage?"
    start, first = time.perf_counter(), None
    for piece in stream(setting("LLM_BASE_URL"), setting("LLM_MODEL"),
                        setting("LLM_API_KEY"), question):
        if first is None:
            first = time.perf_counter() - start
        print(piece, end="", flush=True)
    print(f"\n\nFirst text after {first:.2f} s; "
          f"whole reply after {time.perf_counter() - start:.2f} s")
