"""Draw Figures 4.2, 4.4, 4.5 and 4.6 from the chapter's data and outputs.

Run Listings 4.4 and 4.9 first; they save the data these charts read.
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from listing_04_06 import CLASSES, FashionMNIST  # noqa: E402

NAVY, TEAL, GOLD, GREY = "#1B2A41", "#0E9AA7", "#C9A227", "#6B7280"
plt.rcParams.update({"font.family": "Inter", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "output"
save = lambda fig, name: fig.savefig(out / name, dpi=300, bbox_inches="tight")

# Figure 4.2: common activation functions.
z = np.linspace(-4, 4, 400)
fig, axes = plt.subplots(1, 3, figsize=(6.8, 2.1), sharex=True)
curves = [("ReLU", np.maximum(0, z), NAVY), ("sigmoid", 1 / (1 + np.exp(-z)), TEAL),
          ("tanh", np.tanh(z), GOLD)]
for ax, (name, y, colour) in zip(axes, curves):
    ax.axhline(0, color="#D1D5DB", lw=0.8); ax.axvline(0, color="#D1D5DB", lw=0.8)
    ax.plot(z, y, color=colour, lw=2)
    ax.set_title(name, fontsize=9); ax.set_xlabel("z")
axes[0].set_ylabel("output")
fig.tight_layout(); save(fig, "fig04-02_activations.png")

# Figure 4.4: optimiser paths (data saved by Listing 4.4).
paths = np.load(HERE / "output" / "optimiser_paths.npz")
xs, ys = np.meshgrid(np.linspace(-4.5, 1.5, 200), np.linspace(-1.3, 1.3, 200))
fig, ax = plt.subplots(figsize=(6.4, 2.9))
ax.contour(xs, ys, 0.5 * (xs ** 2 + 25 * ys ** 2), levels=12, colors="#D1D5DB",
           linewidths=0.7)
styles = {"SGD": (NAVY, "o"), "SGD_with_momentum": (TEAL, "s"), "Adam": (GOLD, "^")}
for key, (colour, marker) in styles.items():
    p = paths[key][:25]
    ax.plot(p[:, 0], p[:, 1], color=colour, lw=1.4, marker=marker, ms=3,
            label=key.replace("_", " "))
ax.plot(0, 0, "k*", ms=9, zorder=5)
ax.annotate("minimum", (0, 0), (-0.6, -1.05), fontsize=8,
            arrowprops=dict(arrowstyle="->", color="black", lw=0.8))
ax.set_xlabel("x"); ax.set_ylabel("y"); ax.legend(frameon=False, fontsize=8)
save(fig, "fig04-04_optimisers.png")

# Figure 4.5: one example of each Fashion-MNIST class.
train = FashionMNIST("train")
fig, axes = plt.subplots(2, 5, figsize=(6.4, 2.9))
for c, ax in enumerate(axes.flat):
    i = int((train.y == c).nonzero()[0])
    ax.imshow(train.x[i, 0] * 0.353 + 0.286, cmap="gray_r")
    ax.set_title(CLASSES[c], fontsize=8); ax.axis("off")
fig.tight_layout(); save(fig, "fig04-05_fashion_samples.png")

# Figure 4.6: MLP training and validation loss (data saved by Listing 4.9).
h = np.load(HERE / "output" / "mlp_history.npy")
best = h[h[:, 2].argmin(), 0]
fig, ax = plt.subplots(figsize=(6.0, 2.8))
ax.plot(h[:, 0], h[:, 1], color=NAVY, lw=2, marker="o", ms=3, label="training loss")
ax.plot(h[:, 0], h[:, 2], color=TEAL, lw=2, marker="o", ms=3, label="validation loss")
ax.axvline(best, color=GOLD, ls="--", lw=1.2)
ax.text(best - 0.3, ax.get_ylim()[1] * 0.97, f"best epoch ({int(best)})", ha="right",
        va="top", color="#8A6D0B", fontsize=8)
ax.set_xlabel("epoch"); ax.set_ylabel("cross-entropy loss")
ax.legend(frameon=False)
save(fig, "fig04-06_loss_curves.png")
print("done")
