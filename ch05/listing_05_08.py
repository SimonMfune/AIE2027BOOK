# Listing 5.8  Temperature and top-p sampling  (ch05/listing_05_08.py)
import numpy as np

words = ["approved", "paid", "delayed", "rejected", "reviewed", "banana"]
logits = np.array([3.0, 2.5, 1.5, 1.0, 0.5, -2.0])  # scores for the next word


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


def top_p(probs, p):
    """Keep the smallest set of words whose probabilities add up to at least p."""
    order = np.argsort(probs)[::-1]
    keep = order[: np.searchsorted(np.cumsum(probs[order]), p) + 1]
    kept = np.zeros_like(probs)
    kept[keep] = probs[keep]
    return kept / kept.sum()


rng = np.random.default_rng(0)
print("Next word after 'The claim was ...'")
print(f"{'':12}" + "".join(f"{w:>10}" for w in words))
for t in (0.2, 1.0, 1.5):
    probs = softmax(logits / t)  # dividing by t sharpens (t < 1) or flattens (t > 1)
    print(f"T = {t:<8}" + "".join(f"{x:>10.3f}" for x in probs))
probs = top_p(softmax(logits), 0.9)
print(f"{'top-p 0.9':12}" + "".join(f"{x:>10.3f}" for x in probs))

for t in (0.2, 1.5):
    draws = rng.choice(words, size=1000, p=softmax(logits / t))
    print(f"T = {t}: 'banana' drawn {np.sum(draws == 'banana')} times in 1,000")
