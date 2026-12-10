# Listing 3.10  Filling missing values inside a pipeline  (ch03/listing_03_10.py)
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split

from listing_03_09 import make_loans

X, y = make_loans()
rng = np.random.default_rng(seed=1)
X.loc[rng.random(len(X)) < 0.10, "income_k"] = np.nan  # simulate 10% missing incomes
print(f"Missing incomes: {X['income_k'].isna().sum()} of {len(X)}")

X_train, X_test = train_test_split(X, test_size=0.25, random_state=42)
imputer = SimpleImputer(strategy="median", add_indicator=True)
imputer.fit(X_train[["income_k"]])  # learn the median from training data only

print(f"Median learned from training data: {imputer.statistics_[0]:.2f}")
print(imputer.get_feature_names_out())
incomes = X_test[["income_k"]]
sample = pd.concat([incomes[incomes["income_k"].isna()].head(2),
                    incomes[incomes["income_k"].notna()].head(2)])
print(sample["income_k"].to_numpy())  # two missing values, then two present
print(imputer.transform(sample))
