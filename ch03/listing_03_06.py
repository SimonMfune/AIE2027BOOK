# Listing 3.6  Which features matter? Permutation importance  (ch03/listing_03_06.py)
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split

data = load_breast_cancer()
X_train, X_test, y_train, y_test = train_test_split(
    data.data, data.target, test_size=0.25, stratify=data.target, random_state=42)
model = HistGradientBoostingClassifier(random_state=0).fit(X_train, y_train)

# Shuffle one feature at a time on the test set and measure the drop in accuracy.
result = permutation_importance(model, X_test, y_test, n_repeats=20, random_state=0)
order = result.importances_mean.argsort()[::-1][:5]
for i in order:
    print(f"{data.feature_names[i]:22} {result.importances_mean[i]:.3f}"
          f" (std {result.importances_std[i]:.3f})")
