# Listing 3.9  Simulated loans and a ColumnTransformer  (ch03/listing_03_09.py)
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERIC = ["amount_k", "income_k", "term_months", "previous_loans"]
CATEGORICAL = ["district", "employment"]


def make_loans(n: int = 6000, seed: int = 0) -> tuple[pd.DataFrame, np.ndarray]:
    """Simulate Kopa Finance loans; about 3% default (y = 1)."""
    rng = np.random.default_rng(seed)
    income = rng.lognormal(8.6, 0.6, n) / 1000  # monthly income, thousands of Kwacha
    amount = np.round(income * rng.uniform(0.5, 6, n), 1)
    term = rng.choice([6, 12, 24], n, p=[0.30, 0.45, 0.25])
    district = rng.choice(["Lusaka", "Ndola", "Kitwe", "Chipata", "Kasama"], n,
                          p=[0.35, 0.20, 0.20, 0.13, 0.12])
    employment = rng.choice(["salaried", "self-employed", "informal"], n,
                            p=[0.45, 0.30, 0.25])
    previous = rng.poisson(1.2, n)
    score = (-12.8 + 1.9 * amount / income + 2.0 * (employment == "informal")
             + 1.0 * (term == 24) - 0.8 * previous)
    y = (rng.random(n) < 1 / (1 + np.exp(-score))).astype(int)
    X = pd.DataFrame({"amount_k": amount, "income_k": np.round(income, 2),
                      "term_months": term, "district": district,
                      "employment": employment, "previous_loans": previous})
    return X, y


preprocess = ColumnTransformer([
    ("num", StandardScaler(), NUMERIC),
    ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
])

if __name__ == "__main__":
    X, y = make_loans()
    print(X.head(3))
    print(f"Default rate: {y.mean():.3f}")
    Z = preprocess.fit_transform(X)
    print("Transformed shape:", Z.shape)
    print(list(preprocess.get_feature_names_out())[:6])
