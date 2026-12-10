# Listing 4.1  Forward pass of a two-layer network in NumPy  (ch04/listing_04_01.py)
import numpy as np

rng = np.random.default_rng(0)


def relu(z):
    return np.maximum(0, z)


def softmax(z):
    z = z - z.max(axis=1, keepdims=True)  # see Listing 4.2 for why
    e = np.exp(z)
    return e / e.sum(axis=1, keepdims=True)


X = rng.normal(size=(4, 3))  # a batch of 4 examples, 3 features each

W1 = rng.normal(scale=0.5, size=(3, 5))  # layer 1: 3 inputs -> 5 hidden units
b1 = np.zeros(5)
W2 = rng.normal(scale=0.5, size=(5, 3))  # layer 2: 5 hidden units -> 3 classes
b2 = np.zeros(3)

H = relu(X @ W1 + b1)  # hidden activations, shape (4, 5)
logits = H @ W2 + b2  # one score per class, shape (4, 3)
P = softmax(logits)  # probabilities, shape (4, 3)

print("Hidden shape:", H.shape, " Output shape:", P.shape)
print("Share of hidden units switched off by ReLU:", (H == 0).mean())
print("Probabilities:\n", P.round(3))
print("Each row sums to:", P.sum(axis=1).round(6))
print("Parameters:", W1.size + b1.size + W2.size + b2.size)
