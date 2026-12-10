# Listing 3.3  Logistic regression and probabilities  (ch03/listing_03_03.py)
from sklearn.datasets import load_breast_cancer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

X, y = load_breast_cancer(return_X_y=True)  # in this dataset, 1 means benign
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42)

model = make_pipeline(StandardScaler(), LogisticRegression())
model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]  # probability of class 1

print(f"Test accuracy: {model.score(X_test, y_test):.3f}")
print("First five probabilities:", proba[:5].round(3))
for threshold in (0.5, 0.9):
    print(f"Predicted benign at threshold {threshold}: {(proba >= threshold).sum()}")
