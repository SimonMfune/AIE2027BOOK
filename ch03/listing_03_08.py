# Listing 3.8  How leakage inflates a score  (ch03/listing_03_08.py)
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(seed=0)
X = rng.normal(size=(100, 10_000))  # pure noise: 10,000 meaningless features
y = rng.integers(0, 2, size=100)  # random labels: nothing can be learned

# Leaky: choose the 20 "best" features using every label, then cross-validate.
X_chosen = SelectKBest(f_classif, k=20).fit_transform(X, y)
leaky = cross_val_score(LogisticRegression(), X_chosen, y, cv=5)

# Clean: feature selection happens inside each training fold only.
pipe = make_pipeline(SelectKBest(f_classif, k=20), LogisticRegression())
clean = cross_val_score(pipe, X, y, cv=5)

print(f"Leaky accuracy: {leaky.mean():.2f}")
print(f"Clean accuracy: {clean.mean():.2f}  (chance is 0.50)")
