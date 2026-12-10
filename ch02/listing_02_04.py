# Listing 2.4  Projecting wine data onto two components  (ch02/listing_02_04.py)
import numpy as np
from sklearn.datasets import load_wine

X = load_wine().data  # 178 wines, 13 chemical measurements
Z = (X - X.mean(axis=0)) / X.std(axis=0)  # standardise each column first

# The rows of Vt are the principal directions, ordered by importance.
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
explained = S**2 / np.sum(S**2)

projected = Z @ Vt[:2].T  # coordinates along the first two directions
print("Original shape: ", Z.shape)
print("Projected shape:", projected.shape)
print("Share of variance kept by each component:", np.round(explained[:4], 3))
print(f"First two together: {explained[:2].sum():.1%}")
