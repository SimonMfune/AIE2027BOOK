# Listing 2.5  Sampling from three distributions  (ch02/listing_02_05.py)
from pathlib import Path

import numpy as np

rng = np.random.default_rng(seed=11)

bernoulli = rng.random(10_000) < 0.3  # one yes/no outcome, "yes" with p = 0.3
binomial = rng.binomial(n=100, p=0.3, size=10_000)  # "yes" count in 100 tries
averages = rng.uniform(0, 1, size=(10_000, 30)).mean(axis=1)  # means of 30 draws

print(f"Bernoulli: share of yes = {bernoulli.mean():.3f}")
print(f"Binomial:  mean = {binomial.mean():.2f}, std = {binomial.std():.2f}")
print(f"Averages:  mean = {averages.mean():.3f}, std = {averages.std():.3f}")

out = Path(__file__).parent / "output" / "distribution_samples.npz"
out.parent.mkdir(exist_ok=True)  # works in a fresh clone too
np.savez(out, bernoulli=bernoulli, binomial=binomial, averages=averages)  # Figure 2.3
