"""Lab 7 gateway: one public entry point in front of the two services.

It checks an API key, forwards /predict and /ask to the services named in
PREDICT_URL and ASSISTANT_URL, logs every request (Listing 7.10) and logs each
question for quality review only after redacting it (Listing 7.13).
"""
import hmac
import json
import os
import sys
from pathlib import Path

import httpx
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import Response, StreamingResponse

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch07"))
from listing_07_10 import add_request_logging, log  # noqa: E402
from listing_07_13 import redact  # noqa: E402

PREDICT_URL = os.getenv("PREDICT_URL", "http://localhost:8001")
ASSISTANT_URL = os.getenv("ASSISTANT_URL", "http://localhost:8002")


def check_key(x_api_key: str = Header(default="")):
    expected = os.getenv("GATEWAY_KEY", "")
    # compare_digest takes the same time whatever the input, so timing gives no hints
    if not expected or not hmac.compare_digest(x_api_key, expected):
        raise HTTPException(status_code=401, detail="missing or wrong API key")


def create_app(transport=None):
    """transport lets tests replace the network with fake services."""
    app = FastAPI(title="Lab 7 gateway")
    add_request_logging(app, "gateway")
    client = httpx.AsyncClient(transport=transport, timeout=60)

    @app.get("/health")
    async def health():
        status = {}
        for name, url in (("predict", PREDICT_URL), ("assistant", ASSISTANT_URL)):
            try:
                r = await client.get(f"{url}/health", timeout=3)
                status[name] = "ok" if r.status_code == 200 else f"http {r.status_code}"
            except httpx.HTTPError:
                status[name] = "unreachable"
        healthy = all(v == "ok" for v in status.values())
        return Response(json.dumps({"status": "ok" if healthy else "degraded",
                                    **status}), status_code=200 if healthy else 503,
                        media_type="application/json")

    @app.post("/predict", dependencies=[Depends(check_key)])
    async def predict(request: Request):
        r = await client.post(f"{PREDICT_URL}/predict", content=await request.body(),
                              headers={"content-type": "application/json"})
        return Response(r.content, status_code=r.status_code,
                        media_type="application/json")

    @app.post("/ask", dependencies=[Depends(check_key)])
    async def ask(request: Request):
        body = await request.body()
        question = json.loads(body or b"{}").get("question", "")
        log.info(json.dumps({"service": "gateway", "question": redact(question)[0]}))
        upstream = client.build_request("POST", f"{ASSISTANT_URL}/ask", content=body,
                                        headers={"content-type": "application/json"})
        r = await client.send(upstream, stream=True)

        async def pieces():
            try:
                async for chunk in r.aiter_text():
                    yield chunk
            finally:
                await r.aclose()

        return StreamingResponse(pieces(), status_code=r.status_code,
                                 media_type=r.headers.get("content-type"),
                                 headers={"x-pages-retrieved":
                                          r.headers.get("x-pages-retrieved", "")})

    return app
