# Listing 7.2  Testing the service without the real model  (ch07/listing_07_02.py)
import numpy as np
import pytest
from fastapi.testclient import TestClient

import listing_07_01 as service

ZAMBIA_LIKE = {"population": 21e6, "life_expectancy": 66.0,
               "electricity_access_pct": 47.0, "internet_users_pct": 33.0}


class FakePipeline:  # behaves like the saved pipeline, with fixed answers
    feature_names_in_ = np.array(list(ZAMBIA_LIKE))
    classes_ = np.array(["High", "Low", "Lower middle", "Upper middle"])

    def predict_proba(self, rows):
        assert list(rows.columns) == list(self.feature_names_in_)  # order matters
        return np.array([[0.05, 0.20, 0.60, 0.15]])


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(service.joblib, "load", lambda path: FakePipeline())
    with TestClient(service.app) as c:  # "with" runs the start-up code
        yield c


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_prediction(client):
    body = client.post("/predict", json=ZAMBIA_LIKE).json()
    assert body["income_group"] == "Lower middle"
    assert sum(body["probabilities"].values()) == pytest.approx(1.0)


@pytest.mark.parametrize("field, value", [("internet_users_pct", 140),
                                          ("population", -5),
                                          ("life_expectancy", "old")])
def test_bad_input_is_rejected(client, field, value):
    response = client.post("/predict", json={**ZAMBIA_LIKE, field: value})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


def test_missing_field_is_rejected(client):
    incomplete = {k: v for k, v in ZAMBIA_LIKE.items() if k != "population"}
    assert client.post("/predict", json=incomplete).status_code == 422


if __name__ == "__main__":
    raise SystemExit(pytest.main([__file__, "-q", "-p", "no:cacheprovider",
                                "-W", "ignore::pytest.PytestAssertRewriteWarning"]))
