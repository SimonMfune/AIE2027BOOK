# Listing 3.14  Tuning a pipeline with GridSearchCV  (ch03/listing_03_14.py)
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))
grid = {"logisticregression__C": [0.001, 0.01, 0.1, 1, 10, 100]}
search = GridSearchCV(pipe, grid, cv=5, scoring="f1").fit(X_train, y_train)

print("Best C:", search.best_params_["logisticregression__C"])
print(f"Best cross-validated F1: {search.best_score_:.3f}")
print(f"F1 on the untouched test set: {search.score(X_test, y_test):.3f}")
