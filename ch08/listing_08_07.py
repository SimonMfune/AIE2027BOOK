# Listing 8.7  Content-based recommendations and cold start  (ch08/listing_08_07.py)
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

DATA = Path(__file__).resolve().parents[1] / "data" / "bookshop"
books = pd.read_csv(DATA / "books.csv").set_index("book_id")
purchases = pd.read_csv(DATA / "purchases.csv")


def split(purchases, hold_out=2):
    """Each customer's last purchases become the test set: we predict the future."""
    last = purchases.groupby("customer_id")["order"].transform("max")
    test = purchases["order"] > last - hold_out
    return purchases[~test], purchases[test]


class ContentRecommender:
    def __init__(self, books):
        text = books["title"] + ". " + books["genre"] + ". " + books["description"]
        vectors = TfidfVectorizer(stop_words="english").fit_transform(text)
        self.ids = list(books.index)
        self.similar = (vectors @ vectors.T).toarray()  # cosine: rows are unit length

    def recommend(self, owned, k=5):
        if not owned:
            return []  # nothing to go on: see cold_start
        rows = [self.ids.index(b) for b in owned]
        scores = self.similar[rows].mean(axis=0)  # like everything they bought
        scores[rows] = -np.inf  # never recommend what they already have
        return [self.ids[i] for i in np.argsort(-scores)[:k]]


def cold_start(train, books, genre=None, k=5):
    """A new customer: best sellers, in a genre they choose if they choose one."""
    sales = train["book_id"].value_counts()
    if genre:
        sales = sales[sales.index.isin(books.index[books["genre"] == genre])]
    return list(sales.index[:k])


if __name__ == "__main__":
    train, test = split(purchases)
    model = ContentRecommender(books)
    owned = list(train.loc[train.customer_id == "C001", "book_id"])
    print("C001 owns:", [books.at[b, "genre"] for b in owned])
    for b in model.recommend(owned):
        print(f"   {b}  {books.at[b, 'genre']:<10}  {books.at[b, 'title']}")
    print("New customer, likes farming:",
          [books.at[b, "title"] for b in cold_start(train, books, "farming", 3)])
