# Listing 3.11  Naledi's model against a baseline  (ch03/listing_03_11.py)
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from listing_03_09 import make_loans, preprocess

X, y = make_loans()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

baseline = DummyClassifier(strategy="most_frequent").fit(X_train, y_train)
model = make_pipeline(preprocess, LogisticRegression(class_weight="balanced"))
model.fit(X_train, y_train)

for name, clf in [("Always 'no default'", baseline), ("Logistic regression", model)]:
    pred = clf.predict(X_test)
    print(f"== {name}: accuracy {clf.score(X_test, y_test):.3f}")
    print(confusion_matrix(y_test, pred))
    print(classification_report(y_test, pred, digits=2, zero_division=0,
                                target_names=["repaid", "default"]))
