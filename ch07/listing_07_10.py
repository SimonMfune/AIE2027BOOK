# Listing 7.10  Structured request logging as middleware  (ch07/listing_07_10.py)
import json
import logging
import sys
import time
import uuid

from fastapi import FastAPI, Request

log = logging.getLogger("requests")
log.addHandler(logging.StreamHandler(sys.stdout))  # containers log to stdout
log.setLevel(logging.INFO)


def add_request_logging(app: FastAPI, service: str):
    @app.middleware("http")
    async def log_request(request: Request, call_next):
        request_id = request.headers.get("x-request-id", uuid.uuid4().hex[:8])
        start = time.perf_counter()
        status = 500  # stays 500 if the handler raises
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["x-request-id"] = request_id  # lets callers report it
            return response
        finally:
            # One JSON object per line. The log service adds the timestamp.
            log.info(json.dumps({
                "service": service, "request_id": request_id,
                "path": request.url.path, "status": status,
                "ms": round((time.perf_counter() - start) * 1000, 1)},
                separators=(",", ":")))


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    demo = FastAPI()
    add_request_logging(demo, "demo")

    @demo.get("/slow")
    def slow():
        time.sleep(0.12)
        return {"ok": True}

    @demo.get("/broken")
    def broken():
        raise RuntimeError("bug")

    client = TestClient(demo, raise_server_exceptions=False)
    client.get("/slow", headers={"x-request-id": "abc123"})
    client.get("/broken")
    client.get("/missing")
