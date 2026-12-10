# Listing 3.16  A full pipeline: fit, evaluate, save, reload  (ch03/listing_03_16.py)
from pathlib import Path

import joblib
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from listing_03_09 import make_loans, preprocess

X, y = make_loans()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

pipeline = Pipeline([
    ("preprocess", preprocess),
    ("model", HistGradientBoostingClassifier(class_weight="balanced",
                                             random_state=0)),
])
pipeline.fit(X_train, y_train)
proba = pipeline.predict_proba(X_test)[:, 1]
print(f"Average precision on the test set: "
      f"{average_precision_score(y_test, proba):.3f}")

path = Path(__file__).parent / "output" / "loan_pipeline.joblib"
path.parent.mkdir(exist_ok=True)
joblib.dump(pipeline, path)  # saves preprocessing and model together

reloaded = joblib.load(path)  # only ever load files you created yourself
same = (reloaded.predict_proba(X_test)[:, 1] == proba).all()
print(f"Saved {path.name}; reloaded predictions identical: {same}")
