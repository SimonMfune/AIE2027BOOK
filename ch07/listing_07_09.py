# Listing 7.9  Tracking runs and registering a model  (ch07/listing_07_09.py)
import logging
import os
import sys
import warnings
from pathlib import Path

os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")  # quieter start-up
import mlflow  # noqa: E402
from mlflow import MlflowClient  # noqa: E402
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ch03"))
from listing_03_09 import make_loans, preprocess  # noqa: E402

logging.getLogger("mlflow").setLevel(logging.ERROR)  # keep the output short
warnings.filterwarnings("ignore", category=UserWarning)
mlflow.set_tracking_uri(f"sqlite:///{ROOT / 'mlflow.db'}")  # a local file database
mlflow.set_experiment("kopa-default")
X, y = make_loans()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=0)

candidates = {f"logistic C={c}": LogisticRegression(C=c, max_iter=1000)
              for c in (0.01, 1.0, 100.0)}
results = {}
for name, model in candidates.items():
    with mlflow.start_run(run_name=name):
        pipe = make_pipeline(preprocess, model).fit(X_train, y_train)
        ap = average_precision_score(y_test, pipe.predict_proba(X_test)[:, 1])
        mlflow.log_params({"model": type(model).__name__, "C": model.C,
                           "rows": len(X_train)})
        mlflow.log_metric("average_precision", ap)
        info = mlflow.sklearn.log_model(pipe, name="model",
                                        input_example=X_test.head(2))
        results[info.model_uri] = (name, ap)
        print(f"{name:<16} average precision {ap:.3f}")

best_uri = max(results, key=lambda uri: results[uri][1])
version = mlflow.register_model(best_uri, "kopa-default")
MlflowClient().set_registered_model_alias("kopa-default", "champion", version.version)
print(f"Registered {results[best_uri][0]!r} as kopa-default version "
      f"{version.version}, alias 'champion'")

champion = mlflow.sklearn.load_model("models:/kopa-default@champion")  # by alias
print("Champion's default probability for the first test loan:",
      round(float(champion.predict_proba(X_test.head(1))[0, 1]), 3))
