"""Draw Figures 2.3, 2.4 and 2.6 from the data the chapter's listings produce."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from listing_02_11 import fit, x, y  # noqa: E402

NAVY, TEAL, GOLD, GREY = "#1B2A41", "#0E9AA7", "#C9A227", "#6B7280"
plt.rcParams.update({"font.family": "Inter", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "output"

# Figure 2.3: three distributions (data saved by Listing 2.5).
data = np.load(HERE / "output" / "distribution_samples.npz")
fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.2))
yes = data["bernoulli"].mean()
axes[0].bar(["no (0)", "yes (1)"], [1 - yes, yes], color=[GREY, TEAL])
axes[0].set_title("Bernoulli, p = 0.3", fontsize=9)
axes[0].set_ylabel("Share of draws")
axes[1].hist(data["binomial"], bins=np.arange(10.5, 51.5, 1), color=TEAL)
axes[1].set_title("Binomial, n = 100, p = 0.3", fontsize=9)
axes[1].set_xlabel("Number of yes outcomes")
axes[2].hist(data["averages"], bins=40, color=NAVY)
axes[2].set_title("Averages of 30 uniform draws", fontsize=9)
axes[2].set_xlabel("Average")
for ax in axes[1:]:
    ax.set_yticks([])
fig.tight_layout()
fig.savefig(out_dir / "fig02-03_distributions.png", dpi=300, bbox_inches="tight")

# Figure 2.4: bootstrap distribution of accuracy (data saved by Listing 2.8).
boot = np.load(HERE / "output" / "bootstrap_accuracies.npy")
low, high = np.percentile(boot, [2.5, 97.5])
fig, ax = plt.subplots(figsize=(6.2, 2.8))
edges = np.arange(0.799, 0.925, 0.004)  # accuracy moves in steps of 1/500
ax.hist(boot, bins=edges, color=TEAL, alpha=0.85, edgecolor="white")
for v in (low, high):
    ax.axvline(v, color=GOLD, lw=2)
ax.axvline(0.862, color=NAVY, lw=1.5, ls="--")
ax.set_ylim(top=ax.get_ylim()[1] * 1.15)
ax.text(0.862, ax.get_ylim()[1] * 0.98, "observed 0.862", color=NAVY, va="top", ha="center",
        bbox={"fc": "white", "ec": "none", "pad": 1})
ax.text(low, ax.get_ylim()[1] * 0.6, f"2.5%\n{low:.3f} ", color="#8A6D0B", ha="right")
ax.text(high, ax.get_ylim()[1] * 0.6, f" 97.5%\n {high:.3f}", color="#8A6D0B", ha="left")
ax.set_xlabel("Accuracy on a resampled test set")
ax.set_ylabel("Number of resamples")
fig.savefig(out_dir / "fig02-04_bootstrap.png", dpi=300, bbox_inches="tight")

# Figure 2.6: loss curves for three learning rates (fit() from Listing 2.11).
fig, ax = plt.subplots(figsize=(6.2, 2.8))
for lr, colour in [(0.01, GREY), (0.3, TEAL), (0.9, GOLD)]:
    _, _, history = fit(x, y, lr=lr, steps=40)
    ax.plot(range(1, 41), history, color=colour, lw=2, label=f"learning rate {lr}")
ax.set_yscale("log")
ax.set_ylim(0.05, 1e4)
ax.annotate("learning rate 0.9 keeps growing\noff the chart: the loss explodes", xy=(3.4, 6e3),
            xytext=(14, 300), color="#8A6D0B", fontsize=8.5,
            arrowprops={"arrowstyle": "-|>", "color": GOLD})
ax.set_xlabel("Step")
ax.set_ylabel("Mean squared error (log scale)")
ax.legend(frameon=False)
fig.savefig(out_dir / "fig02-06_learning_rates.png", dpi=300, bbox_inches="tight")
print("Saved Figures 2.3, 2.4 and 2.6")
