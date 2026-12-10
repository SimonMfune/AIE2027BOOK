"""Lab 3 reference solution: train and save the income-group pipeline.

Run from the repository root after Lab 1 has written data/wb_indicators.csv:
    python labs/lab03/train.py
It prints the cross-validation table and saves models/lab03_pipeline.joblib,
which Chapter 7 serves. The log transforms are inside the pipeline, so the
saved file accepts raw indicator values.
"""
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[2]
LOGGED = ["population", "gdp_per_person_usd"]
PLAIN = ["life_expectancy", "electricity_access_pct", "internet_users_pct"]


def make_pipeline_for(features, model):
    logged = [c for c in LOGGED if c in features]
    prep = ColumnTransformer([
        ("log", make_pipeline(SimpleImputer(strategy="median"),
                              FunctionTransformer(np.log10), StandardScaler()),
         logged),
        ("plain", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
         [c for c in PLAIN if c in features]),
    ])
    return make_pipeline(prep, model)


def main(csv_path):
    if not Path(csv_path).exists():
        sys.exit(f"{csv_path} not found. Run python labs/lab01/build_dataset.py first.")
    data = pd.read_csv(csv_path).dropna(subset=["income_group"])
    y = data["income_group"]
    folds = StratifiedKFold(5, shuffle=True, random_state=0)
    models = {"dummy": DummyClassifier(strategy="most_frequent"),
              "tree": DecisionTreeClassifier(max_depth=4, random_state=0),
              "boosting": HistGradientBoostingClassifier(random_state=0)}
    for label, features in [("with GDP", LOGGED + PLAIN),
                            ("without GDP", ["population"] + PLAIN)]:
        for name, model in models.items():
            pipe = make_pipeline_for(features, model)
            f1 = cross_val_score(pipe, data[features], y, cv=folds,
                                 scoring="f1_macro")
            print(f"{label:<12} {name:<9} macro F1 {f1.mean():.3f} ± {f1.std():.3f}")
    # The book's choice: boosting without GDP, which is close to the label itself
    features = ["population"] + PLAIN
    model = HistGradientBoostingClassifier(random_state=0)
    final = make_pipeline_for(features, model)
    final.fit(data[features], y)
    out = ROOT / "models" / "lab03_pipeline.joblib"
    out.parent.mkdir(exist_ok=True)
    joblib.dump(final, out)
    print(f"Saved {out.relative_to(ROOT)} using {features}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ROOT / "data" / "wb_indicators.csv")
