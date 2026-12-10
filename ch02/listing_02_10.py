# Listing 2.10  Checking a gradient numerically  (ch02/listing_02_10.py)
import numpy as np

rng = np.random.default_rng(seed=0)
X = rng.normal(size=(50, 3))
y = rng.normal(size=50)


def loss(w: np.ndarray) -> float:
    """Mean squared error of the linear model X @ w."""
    return float(np.mean((X @ w - y) ** 2))


def gradient(w: np.ndarray) -> np.ndarray:
    """The gradient of loss(w), worked out by hand with the chain rule."""
    return 2 / len(y) * X.T @ (X @ w - y)


def numerical_gradient(w: np.ndarray, h: float = 1e-6) -> np.ndarray:
    """Estimate each partial derivative by nudging one weight up and down."""
    grad = np.zeros_like(w)
    for j in range(len(w)):
        step = np.zeros_like(w)
        step[j] = h
        grad[j] = (loss(w + step) - loss(w - step)) / (2 * h)
    return grad


w = np.array([0.5, -1.0, 2.0])
print("By hand:  ", np.round(gradient(w), 6))
print("Numerical:", np.round(numerical_gradient(w), 6))
gap = np.abs(gradient(w) - numerical_gradient(w)).max()
print(f"Largest difference: {gap:.1e}")
