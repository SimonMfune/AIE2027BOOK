# Listing 3.12  Choosing a threshold by cost  (ch03/listing_03_12.py)
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from listing_03_09 import make_loans, preprocess

# Illustrative costs in Kwacha: a missed default and one officer review.
COST_MISSED_DEFAULT = 15_000
COST_REVIEW = 150

X, y = make_loans()
X_rest, X_test, y_rest, y_test = train_test_split(X, y, test_size=0.25,
                                                  stratify=y, random_state=42)
X_train, X_val, y_train, y_val = train_test_split(X_rest, y_rest, test_size=0.25,
                                                  stratify=y_rest, random_state=0)
model = make_pipeline(preprocess, LogisticRegression(class_weight="balanced"))
model.fit(X_train, y_train)


def total_cost(y_true: np.ndarray, proba: np.ndarray, threshold: float) -> float:
    """Cost of reviewing every flagged loan plus every default that was missed."""
    flagged = proba >= threshold
    missed = (~flagged & (y_true == 1)).sum()
    return flagged.sum() * COST_REVIEW + missed * COST_MISSED_DEFAULT


thresholds = np.round(np.arange(0.05, 1.0, 0.05), 2)
val_proba = model.predict_proba(X_val)[:, 1]
costs = np.array([total_cost(y_val, val_proba, t) for t in thresholds])
best = thresholds[costs.argmin()]
print(f"Cheapest threshold on validation data: {best}")

test_proba = model.predict_proba(X_test)[:, 1]
for t in (0.5, best):
    print(f"Test cost at threshold {t}: K{total_cost(y_test, test_proba, t):,.0f}")

out = Path(__file__).parent / "output" / "threshold_costs.npz"  # Figure 3.8
out.parent.mkdir(exist_ok=True)
np.savez(out, thresholds=thresholds, costs=costs)
