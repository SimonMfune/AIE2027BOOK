# Listing 2.7  Mean, median and one extreme value  (ch02/listing_02_07.py)
import numpy as np

rng = np.random.default_rng(seed=5)
# Simulated monthly incomes in Kwacha: most are modest, a few are large.
incomes = rng.lognormal(mean=8.5, sigma=0.9, size=1_000)

print(f"Mean:   K{incomes.mean():,.0f}")
print(f"Median: K{np.median(incomes):,.0f}")
print(f"Std (ddof=1): K{incomes.std(ddof=1):,.0f}")

with_outlier = np.append(incomes, 2_000_000)  # one very large income
print(f"After one extreme value: mean K{with_outlier.mean():,.0f}, "
      f"median K{np.median(with_outlier):,.0f}")
