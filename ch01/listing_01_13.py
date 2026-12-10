# Listing 1.13  Standardising columns with broadcasting  (ch01/listing_01_13.py)
import numpy as np

# Four observations (rows) of three features (columns).
X = np.array([
    [1.0, 200.0, 0.5],
    [2.0, 220.0, 0.7],
    [3.0, 260.0, 0.4],
    [4.0, 320.0, 0.6],
])
mean = X.mean(axis=0)  # one mean per column, shape (3,)
std = X.std(axis=0)

Z = (X - mean) / std  # (4, 3) minus (3,) broadcasts across every row

print(X.shape, mean.shape)
print(np.round(Z, 2))
print(np.round(Z.mean(axis=0), 2) + 0.0, np.round(Z.std(axis=0), 2))
