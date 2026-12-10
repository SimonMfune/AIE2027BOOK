# Listing 3.13  Cross-validated scores  (ch03/listing_03_13.py)
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
model = make_pipeline(StandardScaler(), LogisticRegression())
folds = StratifiedKFold(n_splits=5, shuffle=True, random_state=0)

scores = cross_validate(model, X, y, cv=folds, scoring=["accuracy", "f1", "roc_auc"])
for metric in ("accuracy", "f1", "roc_auc"):
    values = scores[f"test_{metric}"]
    print(f"{metric:9} per fold {values.round(3)}  mean {values.mean():.3f}"
          f" (std {values.std():.3f})")
