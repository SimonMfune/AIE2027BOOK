# Listing 2.12  Why feature scaling matters  (ch02/listing_02_12.py)
import numpy as np

from listing_02_11 import fit

rng = np.random.default_rng(seed=4)
size = rng.uniform(50, 300, size=100)  # house size in square metres
# True slope 0.8 and intercept 20, plus noise.
price = 0.8 * size + 20 + rng.normal(scale=10, size=100)


def report(label: str, w: float, b: float, loss: float) -> None:
    """Print the fitted line, or "diverged" if the loss is no longer finite."""
    status = "diverged"
    if np.isfinite(loss):
        status = f"slope = {w:7.3f}  intercept = {b:7.2f}"
    print(f"{label:28} {status}")


with np.errstate(all="ignore"):  # silence overflow warnings from the failed run
    w, b, hist = fit(size, price, lr=0.3, steps=200)
report("raw feature, lr = 0.3", w, b, hist[-1])

w, b, hist = fit(size, price, lr=1e-5, steps=200)
report("raw feature, lr = 0.00001", w, b, hist[-1])

mu, sigma = size.mean(), size.std()
w, b, hist = fit((size - mu) / sigma, price, lr=0.3, steps=200)
report("standardised, lr = 0.3", w / sigma, b - w * mu / sigma, hist[-1])
