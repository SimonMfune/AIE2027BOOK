# Listing 3.2  Measuring regression errors  (ch03/listing_03_02.py)
from pathlib import Path

import numpy as np
from sklearn.datasets import load_diabetes
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.model_selection import train_test_split

X, y = load_diabetes(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25,
                                                    random_state=42)

for name, model in [("predict the mean", DummyRegressor()),
                    ("linear regression", LinearRegression())]:
    pred = model.fit(X_train, y_train).predict(X_test)
    mae = mean_absolute_error(y_test, pred)
    rmse = root_mean_squared_error(y_test, pred)
    print(f"{name:18} MAE {mae:5.1f}   RMSE {rmse:5.1f}")

out = Path(__file__).parent / "output" / "residuals.npz"  # data for Figure 3.2
out.parent.mkdir(exist_ok=True)
np.savez(out, predicted=pred, residual=y_test - pred)
