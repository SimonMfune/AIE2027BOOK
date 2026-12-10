"""Draw Figures 5.2 and 5.4 from the chapter's data."""
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import make_pipeline

HERE = Path(__file__).parent
NAVY, TEAL, GOLD, GREY = "#1B2A41", "#0E9AA7", "#C9A227", "#6B7280"
plt.rcParams.update({"font.family": "Inter", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "output"

# Figure 5.2: the 20 claim emails in two TF-IDF and SVD dimensions.
claims = [json.loads(line) for line in
          open(HERE.parent / "data" / "claims" / "claims.jsonl", encoding="utf-8")]
xy = make_pipeline(TfidfVectorizer(stop_words="english"),
                   TruncatedSVD(n_components=2, random_state=0)).fit_transform(
    [c["email"] for c in claims])
colours = {"motor": NAVY, "household": TEAL, "travel": GOLD, "business": GREY}
markers = {"motor": "o", "household": "s", "travel": "^", "business": "D"}
fig, ax = plt.subplots(figsize=(6.2, 3.6))
for kind, colour in colours.items():
    idx = [i for i, c in enumerate(claims) if c["gold"]["claim_type"] == kind]
    ax.scatter(xy[idx, 0], xy[idx, 1], c=colour, marker=markers[kind], s=42, label=kind)
for (x, y), c in zip(xy, claims):
    ax.annotate(c["id"], (x, y), (4, 3), textcoords="offset points", fontsize=7,
                color="#374151")
ax.set_xlabel("dimension 1"); ax.set_ylabel("dimension 2")
ax.legend(frameon=False, fontsize=8)
fig.savefig(out / "fig05-02_embedding_space.png", dpi=300, bbox_inches="tight")

# Figure 5.4: next-word probabilities at three temperatures (as in Listing 5.8).
words = ["approved", "paid", "delayed", "rejected", "reviewed", "banana"]
logits = np.array([3.0, 2.5, 1.5, 1.0, 0.5, -2.0])
fig, ax = plt.subplots(figsize=(6.2, 2.8))
width = 0.26
for k, (t, colour) in enumerate([(0.2, NAVY), (1.0, TEAL), (1.5, GOLD)]):
    p = np.exp(logits / t - (logits / t).max())
    ax.bar(np.arange(6) + (k - 1) * width, p / p.sum(), width, color=colour,
           label=f"temperature {t}")
ax.set_xticks(np.arange(6), words); ax.set_ylabel("probability")
ax.legend(frameon=False, fontsize=8)
fig.savefig(out / "fig05-04_temperature.png", dpi=300, bbox_inches="tight")
print("done")
