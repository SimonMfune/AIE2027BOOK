"""Draw Figures 3.2 to 3.9 from the chapter's data and models."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.datasets import load_breast_cancer, load_wine
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_curve
from sklearn.model_selection import train_test_split, validation_curve
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier, plot_tree

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
from listing_03_09 import make_loans, preprocess  # noqa: E402

NAVY, TEAL, GOLD, GREY = "#1B2A41", "#0E9AA7", "#C9A227", "#6B7280"
plt.rcParams.update({"font.family": "Inter", "font.size": 9,
                     "axes.spines.top": False, "axes.spines.right": False})
out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "output"
save = lambda fig, name: fig.savefig(out / name, dpi=300, bbox_inches="tight")

cancer = load_breast_cancer()

# Figure 3.2: residuals of the linear regression (data saved by Listing 3.2).
res = np.load(HERE / "output" / "residuals.npz")
fig, ax = plt.subplots(figsize=(5.6, 2.8))
ax.scatter(res["predicted"], res["residual"], s=12, color=TEAL)
ax.axhline(0, color=NAVY, lw=1.2)
ax.set_xlabel("Predicted disease progression")
ax.set_ylabel("Actual minus predicted")
save(fig, "fig03-02_residuals.png")

# Figure 3.3: logistic regression decision boundary on two features.
X2 = StandardScaler().fit_transform(cancer.data[:, :2])
clf = LogisticRegression().fit(X2, cancer.target)
xx, yy = np.meshgrid(np.linspace(-2.5, 4, 300), np.linspace(-2.5, 4.5, 300))
zz = clf.predict_proba(np.c_[xx.ravel(), yy.ravel()])[:, 1].reshape(xx.shape)
fig, ax = plt.subplots(figsize=(5.2, 3.4))
ax.contourf(xx, yy, zz, levels=[0, 0.5, 1], colors=["#FAF3DC", "#E3F4F5"])
ax.contour(xx, yy, zz, levels=[0.5], colors=[NAVY], linewidths=1.5)
for label, colour, name in [(0, GOLD, "malignant (0)"), (1, TEAL, "benign (1)")]:
    pts = X2[cancer.target == label]
    ax.scatter(pts[:, 0], pts[:, 1], s=9, color=colour, label=name, alpha=0.8)
ax.set_xlabel("Mean radius (standardised)")
ax.set_ylabel("Mean texture (standardised)")
ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
save(fig, "fig03-03_decision_boundary.png")

# Figure 3.4: a depth-2 tree.
X_tr, _, y_tr, _ = train_test_split(cancer.data, cancer.target, test_size=0.25,
                                    stratify=cancer.target, random_state=42)
tree = DecisionTreeClassifier(max_depth=2, random_state=0).fit(X_tr, y_tr)
fig, ax = plt.subplots(figsize=(6.6, 3.2))
plot_tree(tree, feature_names=cancer.feature_names, class_names=["malignant", "benign"],
          filled=True, rounded=True, impurity=True, fontsize=7, ax=ax)
for t in ax.texts:  # recolour boxes in the brand palette
    box = t.get_bbox_patch()
    if box is not None:
        box.set_facecolor("#E3F4F5" if "benign" in t.get_text() else "#FAF3DC")
        box.set_edgecolor(TEAL if "benign" in t.get_text() else GOLD)
save(fig, "fig03-04_tree.png")

# Figure 3.5: k-means clusters in PCA space.
Xw = StandardScaler().fit_transform(load_wine().data)
labels = KMeans(n_clusters=3, n_init=10, random_state=0).fit_predict(Xw)
P = PCA(n_components=2).fit_transform(Xw)
fig, ax = plt.subplots(figsize=(5.2, 3.2))
for k, colour in zip(range(3), [NAVY, TEAL, GOLD]):
    ax.scatter(P[labels == k, 0], P[labels == k, 1], s=12, color=colour, label=f"cluster {k}")
ax.set_xlabel("First principal component")
ax.set_ylabel("Second principal component")
ax.legend(frameon=False)
save(fig, "fig03-05_clusters.png")

# Figures 3.6 and 3.7 use the simulated loans and the model from Listing 3.11.
X, y = make_loans()
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=42)
model = make_pipeline(preprocess, LogisticRegression(class_weight="balanced")).fit(X_tr, y_tr)
pred = model.predict(X_te)
cm = np.array([[((y_te == a) & (pred == b)).sum() for b in (0, 1)] for a in (0, 1)])
fig, ax = plt.subplots(figsize=(4.2, 3.0))
ax.imshow([[0, 1], [1, 0]], cmap=matplotlib.colors.ListedColormap(["#E3F4F5", "#FAF3DC"]))
names = [["true negative", "false positive"], ["false negative", "true positive"]]
for i in range(2):
    for j in range(2):
        ax.text(j, i, f"{cm[i, j]:,}\n{names[i][j]}", ha="center", va="center", fontsize=9)
ax.set_xticks([0, 1], ["predicted repaid", "predicted default"])
ax.set_yticks([0, 1], ["actually repaid", "actually defaulted"])
for s in ax.spines.values():
    s.set_visible(False)
save(fig, "fig03-06_confusion_matrix.png")

proba = model.predict_proba(X_te)[:, 1]
precision, recall, thresholds = precision_recall_curve(y_te, proba)
fig, ax = plt.subplots(figsize=(5.6, 2.8))
ax.plot(thresholds, precision[:-1], color=NAVY, lw=2, label="precision")
ax.plot(thresholds, recall[:-1], color=TEAL, lw=2, label="recall")
ax.axvline(0.5, color=GOLD, ls="--", lw=1.2)
ax.text(0.51, 0.92, "default threshold 0.5", color="#8A6D0B", fontsize=8)
ax.set_xlabel("Threshold on predicted probability of default")
ax.set_ylim(0, 1.02)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.02, 0.62))
save(fig, "fig03-07_precision_recall.png")

# Figure 3.8: total cost by threshold (data saved by Listing 3.12).
tc = np.load(HERE / "output" / "threshold_costs.npz")
fig, ax = plt.subplots(figsize=(5.6, 2.6))
ax.plot(tc["thresholds"], tc["costs"] / 1000, color=TEAL, lw=2, marker="o", ms=3)
best = tc["thresholds"][tc["costs"].argmin()]
ax.axvline(best, color=GOLD, ls="--", lw=1.2)
ax.text(best + 0.01, ax.get_ylim()[1] * 0.92, f"cheapest: {best}", color="#8A6D0B", fontsize=8)
ax.set_xlabel("Threshold on predicted probability of default")
ax.set_ylabel("Total cost, thousands of K")
save(fig, "fig03-08_threshold_cost.png")

# Figure 3.9: validation curve for the regularisation setting C.
pipe = make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000))
Cs = np.logspace(-4, 3, 15)
train_s, val_s = validation_curve(pipe, cancer.data, cancer.target,
                                  param_name="logisticregression__C", param_range=Cs,
                                  cv=5, scoring="f1")
fig, ax = plt.subplots(figsize=(5.6, 2.8))
ax.semilogx(Cs, train_s.mean(axis=1), color=NAVY, lw=2, label="training F1")
ax.semilogx(Cs, val_s.mean(axis=1), color=TEAL, lw=2, label="cross-validated F1")
ax.set_xlabel("C (larger means weaker regularisation)")
ax.set_ylabel("F1 score")
ax.legend(frameon=False)
save(fig, "fig03-09_validation_curve.png")
print("Saved Figures 3.2 to 3.9")
