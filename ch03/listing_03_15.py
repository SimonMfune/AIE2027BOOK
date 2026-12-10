# Listing 3.15  Randomised search for gradient boosting  (ch03/listing_03_15.py)
from scipy.stats import loguniform, randint
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV, train_test_split
from sklearn.pipeline import Pipeline

from listing_03_09 import make_loans, preprocess

X, y = make_loans()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

pipe = Pipeline([("preprocess", preprocess),
                 ("model", HistGradientBoostingClassifier(class_weight="balanced",
                                                          random_state=0))])
space = {
    "model__learning_rate": loguniform(0.01, 0.3),
    "model__max_leaf_nodes": randint(4, 32),
    "model__min_samples_leaf": randint(10, 100),
}
search = RandomizedSearchCV(pipe, space, n_iter=15, cv=3, random_state=0,
                            scoring="average_precision").fit(X_train, y_train)

for name, value in search.best_params_.items():
    print(f"{name.split('__')[1]:16} {value:.3f}" if isinstance(value, float)
          else f"{name.split('__')[1]:16} {value}")
print(f"Cross-validated average precision: {search.best_score_:.3f}")
print(f"Test average precision: {search.score(X_test, y_test):.3f}")
