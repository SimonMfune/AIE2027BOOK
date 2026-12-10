# Listing 3.1  Linear regression on the diabetes data  (ch03/listing_03_01.py)
from sklearn.datasets import load_diabetes
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True, as_frame=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25,
                                                    random_state=42)

model = LinearRegression().fit(X_train, y_train)

print(f"Intercept: {model.intercept_:.1f}")
largest = sorted(zip(X.columns, model.coef_), key=lambda t: -abs(t[1]))[:4]
for name, coef in largest:
    print(f"  {name:4} {coef:8.1f}")
print(f"R-squared on the test set: {model.score(X_test, y_test):.2f}")
