# Listing 7.3  A streaming endpoint for the assistant  (ch07/listing_07_03.py)
import os
import sys
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch06"))
from listing_06_06 import build_index  # noqa: E402
from listing_06_07 import SYSTEM, build_prompt  # noqa: E402
from listing_06_09 import THRESHOLD  # noqa: E402


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)


class LiveModel:  # streams from the provider named in LLM_* (Listing 6.2)
    def stream(self, system, user):
        from listing_06_02 import stream
        prompt = f"{system}\n\n{user}"
        yield from stream(os.environ["LLM_BASE_URL"], os.environ["LLM_MODEL"],
                          os.environ["LLM_API_KEY"], prompt)


def create_app(model=None):
    app = FastAPI(title="Field guide assistant")
    index, llm = build_index(), model or LiveModel()  # built once per process

    @app.get("/health")
    def health():
        return {"status": "ok", "chunks": len(index.chunks)}

    @app.post("/ask")
    def ask(q: Question):
        hits = index.search(q.question, 5)
        pages = sorted({chunk.page for chunk, _ in hits})
        headers = {"X-Pages-Retrieved": ",".join(map(str, pages))}
        if hits[0][1] < THRESHOLD:  # decline before paying for a model call
            return StreamingResponse(iter(["NOT IN GUIDE"]), headers=headers)
        pieces = llm.stream(SYSTEM, build_prompt(q.question, hits))
        return StreamingResponse(pieces, media_type="text/plain", headers=headers)

    return app


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    class StubStream:
        def stream(self, system, user):
            yield from ["About ", "50,000 ", "plants ", "per ", "hectare ",
                        "[page 6]."]

    client = TestClient(create_app(StubStream()))
    for question in ["How many maize plants per hectare?", "Price of tomatoes?"]:
        with client.stream("POST", "/ask", json={"question": question}) as r:
            print(f"{question}  (pages {r.headers['x-pages-retrieved']})")
            print("   pieces:", [piece for piece in r.iter_text()])
