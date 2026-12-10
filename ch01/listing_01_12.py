# Listing 1.12  A Python loop against a vectorised expression  (ch01/listing_01_12.py)
import timeit

import numpy as np

rng = np.random.default_rng(seed=42)
prices = rng.uniform(100, 500, size=1_000_000)
price_list = prices.tolist()  # the same numbers as a plain Python list


def with_loop() -> float:
    total = 0.0
    for price in price_list:
        total += price * 1.16
    return total


def vectorised() -> float:
    return float((prices * 1.16).sum())


# Best of five runs each, so one-off start-up costs do not distort the result.
loop_s = min(timeit.repeat(with_loop, number=1, repeat=5))
vec_s = min(timeit.repeat(vectorised, number=1, repeat=5))

print(f"Loop:       {loop_s * 1000:7.1f} ms")
print(f"Vectorised: {vec_s * 1000:7.1f} ms")
print(f"Speed-up:   about {loop_s / vec_s:,.0f} times")
print(f"Same total: {np.isclose(with_loop(), vectorised())}")
