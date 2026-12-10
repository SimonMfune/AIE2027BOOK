# Listing 2.11  Fitting a line with gradient descent  (ch02/listing_02_11.py)
import numpy as np

rng = np.random.default_rng(seed=1)
x = rng.uniform(0, 2, size=100)
y = 3.0 * x + 2.0 + rng.normal(scale=0.3, size=100)  # true slope 3, intercept 2


def fit(x: np.ndarray, y: np.ndarray, lr: float,
        steps: int) -> tuple[float, float, list[float]]:
    """Fit y = w * x + b by gradient descent on the mean squared error."""
    w, b, history = 0.0, 0.0, []
    for _ in range(steps):
        error = w * x + b - y
        history.append(float(np.mean(error**2)))
        w -= lr * 2 * np.mean(error * x)  # Equation (2.9), one weight at a time
        b -= lr * 2 * np.mean(error)
    return w, b, history


if __name__ == "__main__":
    for lr in (0.01, 0.3, 0.9):
        w, b, history = fit(x, y, lr=lr, steps=200)
        print(f"lr = {lr:<4}  w = {w:10.4g}  b = {b:10.4g}"
              f"  final loss = {history[-1]:.3g}")
