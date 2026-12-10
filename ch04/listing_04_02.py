# Listing 4.2  Softmax and cross-entropy  (ch04/listing_04_02.py)
import numpy as np


def softmax_naive(z):
    e = np.exp(z)
    return e / e.sum()


def softmax(z):
    e = np.exp(z - z.max())  # subtracting the largest score changes nothing...
    return e / e.sum()  # ...except that exp can no longer overflow


def cross_entropy(probs, true_class):
    return -np.log(probs[true_class])


z = np.array([2.0, 1.0, 0.1])
print("Softmax:", softmax(z).round(3))
print("Same after adding 1000 to every score:", softmax(z + 1000).round(3))
with np.errstate(over="ignore", invalid="ignore"):
    print("Naive version with +1000:", softmax_naive(z + 1000))

for true_class in (0, 2):
    loss = cross_entropy(softmax(z), true_class)
    print(f"Loss if the true class is {true_class}: {loss:.3f}")
print(f"Loss when guessing evenly over 10 classes: {-np.log(1 / 10):.3f}")
