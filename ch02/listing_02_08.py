# Listing 2.8  A bootstrap confidence interval for accuracy  (ch02/listing_02_08.py)
from pathlib import Path

import numpy as np

rng = np.random.default_rng(seed=3)

# 1 means the model was right on that test example, 0 means it was wrong:
# 431 correct answers out of 500.
correct = np.array([1] * 431 + [0] * 69)
print(f"Test accuracy: {correct.mean():.3f}")

# Resample the test set with replacement many times and recompute accuracy.
boot = np.array([rng.choice(correct, size=correct.size).mean()
                 for _ in range(10_000)])
low, high = np.percentile(boot, [2.5, 97.5])
print(f"95% bootstrap interval: {low:.3f} to {high:.3f}")

out = Path(__file__).parent / "output" / "bootstrap_accuracies.npy"
out.parent.mkdir(exist_ok=True)  # works in a fresh clone too
np.save(out, boot)  # used to draw Figure 2.4
