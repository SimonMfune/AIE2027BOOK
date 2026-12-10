# Listing 3.4  Tree depth against training and test accuracy  (ch03/listing_03_04.py)
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

X, y = load_breast_cancer(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

print("depth  train  test")
for depth in (1, 2, 3, 5, 10, None):
    tree = DecisionTreeClassifier(max_depth=depth, random_state=0)
    tree.fit(X_train, y_train)
    print(f"{str(depth):>5}  {tree.score(X_train, y_train):.3f}  "
          f"{tree.score(X_test, y_test):.3f}")
