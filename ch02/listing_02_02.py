# Listing 2.2  Matrix multiplication and a shape error  (ch02/listing_02_02.py)
import numpy as np

X = np.arange(12.0).reshape(4, 3)  # 4 examples, 3 features
W = np.ones((3, 2))  # maps 3 features to 2 outputs

out = X @ W
print("X:", X.shape, " W:", W.shape, " X @ W:", out.shape)
print(out)

# Row 0 of the result is row 0 of X dotted with each column of W.
print(X[0] @ W[:, 0], X[0] @ W[:, 1])

try:
    W @ X  # (3, 2) @ (4, 3): the inner sizes 2 and 4 do not match
except ValueError as err:
    print("Error:", err)
