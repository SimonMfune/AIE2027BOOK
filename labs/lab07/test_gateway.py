"""Lab 7 gateway tests. The two services are faked, so no containers are needed."""
import sys
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).parent))
import gateway  # noqa: E402

KEY = {"x-api-key": "test-key"}


def fake_services(request: httpx.Request):
    if request.url.path == "/health":
        down = request.url.port == 8002 and "down" in request.headers.get("x-test", "")
        return httpx.Response(503 if down else 200, json={"status": "ok"})
    if request.url.path == "/predict":
        return httpx.Response(200, json={"income_group": "Lower middle income"})
    if request.url.path == "/ask":
        return httpx.Response(200, text="About 50,000 plants [page 6].",
                              headers={"x-pages-retrieved": "6,7,13"})
    return httpx.Response(404)


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GATEWAY_KEY", "test-key")
    app = gateway.create_app(transport=httpx.MockTransport(fake_services))
    return TestClient(app)


def test_requests_without_the_key_are_refused(client):
    assert client.post("/predict", json={}).status_code == 401
    assert client.post("/predict", json={}, headers={"x-api-key": "guess"}
                       ).status_code == 401


def test_predict_is_forwarded(client):
    r = client.post("/predict", json={"population": 1}, headers=KEY)
    assert r.json() == {"income_group": "Lower middle income"}


def test_ask_streams_and_passes_pages(client):
    r = client.post("/ask", json={"question": "Maize spacing?"}, headers=KEY)
    assert r.text.startswith("About 50,000") and r.headers["x-pages-retrieved"]


def test_health_reports_both_services(client):
    assert client.get("/health").json() == {"status": "ok", "predict": "ok",
                                            "assistant": "ok"}


def test_question_is_redacted_in_the_log(client, caplog):
    client.post("/ask", json={"question": "Call 0977 123 456 about maize"},
                headers=KEY)
    logged = caplog.text
    assert "0977" not in logged and "[PHONE]" in logged


def test_no_key_configured_means_closed(client, monkeypatch):
    monkeypatch.delenv("GATEWAY_KEY")
    assert client.post("/predict", json={}, headers=KEY).status_code == 401
