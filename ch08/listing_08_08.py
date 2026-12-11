# Listing 8.8  Matrix factorisation in NumPy  (ch08/listing_08_08.py)
import numpy as np

from listing_08_07 import books, purchases, split


class FactorRecommender:
    """Learns a short vector for every customer and every book, so that a
    customer's vector . a book's vector is high for books they bought."""

    def __init__(self, train, book_ids, factors=12, reg=2.0, rounds=15, seed=0):
        self.customers = sorted(train["customer_id"].unique())
        self.books = list(book_ids)
        row = {c: i for i, c in enumerate(self.customers)}
        col = {b: j for j, b in enumerate(self.books)}
        R = np.zeros((len(self.customers), len(self.books)))  # 1 = bought
        R[train["customer_id"].map(row), train["book_id"].map(col)] = 1.0
        rng = np.random.default_rng(seed)
        U = rng.normal(0, 0.1, (len(self.customers), factors))
        V = rng.normal(0, 0.1, (len(self.books), factors))
        eye = reg * np.eye(factors)
        for _ in range(rounds):  # alternating least squares: fix one, solve the other
            U = R @ V @ np.linalg.inv(V.T @ V + eye)
            V = R.T @ U @ np.linalg.inv(U.T @ U + eye)
        self.R, self.scores = R, U @ V.T
        self.error = np.sqrt(np.mean((R - self.scores) ** 2))

    def recommend(self, customer, k=5):
        if customer not in self.customers:
            return []  # never seen: fall back to cold_start
        i = self.customers.index(customer)
        scores = np.where(self.R[i] > 0, -np.inf, self.scores[i])
        return [self.books[j] for j in np.argsort(-scores)[:k]]


if __name__ == "__main__":
    train, _ = split(purchases)
    model = FactorRecommender(train, books.index)
    print(f"{model.R.shape[0]} customers x {model.R.shape[1]} books, "
          f"{int(model.R.sum())} purchases; fit error {model.error:.3f}")
    for b in model.recommend("C001"):
        print(f"   {b}  {books.at[b, 'genre']:<10}  {books.at[b, 'title']}")
