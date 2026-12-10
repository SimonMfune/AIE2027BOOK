# Listing 2.9  Comparing two models with a paired bootstrap  (ch02/listing_02_09.py)
import numpy as np

rng = np.random.default_rng(seed=9)

# Results of models A and B on the same 500 test examples (1 = correct).
# Both right on 420, only A on 11, only B on 16, both wrong on 53.
a = np.array([1] * 420 + [1] * 11 + [0] * 16 + [0] * 53)
b = np.array([1] * 420 + [0] * 11 + [1] * 16 + [0] * 53)
print(f"Accuracy A = {a.mean():.3f}, B = {b.mean():.3f}, "
      f"difference = {b.mean() - a.mean():+.3f}")

# Resample examples, keeping each example's pair of results together.
idx = rng.integers(0, len(a), size=(10_000, len(a)))
diffs = b[idx].mean(axis=1) - a[idx].mean(axis=1)
low, high = np.percentile(diffs, [2.5, 97.5])
print(f"95% interval for B - A: {low:+.3f} to {high:+.3f}")
print("Interval includes zero:", bool(low <= 0 <= high))
