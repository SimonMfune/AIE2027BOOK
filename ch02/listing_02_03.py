# Listing 2.3  Cosine similarity  (ch02/listing_02_03.py)
import numpy as np


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Return the cosine of the angle between vectors a and b."""
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


# Word counts for (maize, seed, fertiliser) in three product descriptions.
query = np.array([1.0, 1.0, 0.0])
short_seed = np.array([2.0, 2.0, 0.0])  # a short maize seed listing
long_mixed = np.array([10.0, 1.0, 8.0])  # a long, mostly fertiliser listing

for name, item in [("short_seed", short_seed), ("long_mixed", long_mixed)]:
    print(f"{name:10}  dot = {query @ item:5.1f}"
          f"  cosine = {cosine_similarity(query, item):.2f}"
          f"  distance = {np.linalg.norm(query - item):5.2f}")
