"""Project 3 recommendations API. Run from the repository root:
    uvicorn api:app --app-dir projects/recommender"""
import sys
from pathlib import Path

from fastapi import FastAPI

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ch08"))
from listing_08_07 import books, cold_start, purchases  # noqa: E402
from listing_08_08 import FactorRecommender  # noqa: E402

app = FastAPI(title="Mpapa Books recommendations")
model = FactorRecommender(purchases, books.index)  # all purchases, once at start-up


def describe(ids):
    return [{"book_id": b, "title": books.at[b, "title"], "genre": books.at[b, "genre"]}
            for b in ids]


@app.get("/recommend/new")
def for_new_customer(genre: str | None = None, k: int = 5):
    return describe(cold_start(purchases, books, genre, k))


@app.get("/recommend/{customer_id}")
def for_customer(customer_id: str, k: int = 5):
    ids = model.recommend(customer_id, k) or cold_start(purchases, books, k=k)
    return describe(ids)
