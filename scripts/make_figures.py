"""Figures for the results section (run analyze.py first).
fig_shift: F1 on reworded reports and clinician-style notes, Base vs SP+MTD, per model.
fig_threshold: hard-label vs soft-target BERT across decision thresholds.
Writes PDF (for the paper) and PNG (for checking) to manuscript/figures/."""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from common import RES

A = RES / "analysis"
OUT = RES.parent / "manuscript" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, GREY = "#257de0", "#f47230", "#9c9c9c"
plt.rcParams.update({"font.family": "Arial", "font.size": 8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42})

MODELS = ["bert", "distilbert", "roberta", "bdsbert", "deberta", "modernbert", "bcmodernbert"]
NAME = {"bert": "BERT", "distilbert": "DistilBERT", "roberta": "RoBERTa", "bdsbert": "BioDischargeSummaryBERT",
        "modernbert": "ModernBERT", "bcmodernbert": "BioClinical ModernBERT", "deberta": "DeBERTa-v3"}

S = pd.read_csv(A / "summary.csv")
S = S[(S.thr == "tval") & (S["sub"] == "all")]
CS = json.load(open(A / "classical_shifted.json"))


def val(m, c, s):
    r = S[(S.model == m) & (S.config == c) & (S.set == s)].iloc[0]
    return r.F1_mean, r.F1_std


# ---- Figure: wording shift ------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(7.1, 3.0), sharey=True)
ys = list(range(len(MODELS)))[::-1]
for ax, (st, title) in zip(axes, [("reworded", "Reworded reports"), ("notes", "Clinician-style notes")]):
    held = S[(S.set == "heldout") & S.config.isin(["base", "spmtd"])].F1_mean.mean()
    tf = max(CS["tfidf_lr"][st]["F1"], CS["tfidf_svm"][st]["F1"])
    ax.axvline(held, color=INK2, lw=1, ls=":", zorder=1)
    ax.text(held - 0.8, len(MODELS) - 0.15, "held-out, all models", ha="right", va="center", color=INK2, fontsize=7)
    for y, m in zip(ys, MODELS):
        (b, bs), (a, as_) = val(m, "base", st), val(m, "spmtd", st)
        ax.errorbar(b, y + 0.13, xerr=bs, fmt="o", ms=6, color=GREY, mec="white", mew=1, ecolor=GREY, elinewidth=1, capsize=0, zorder=3)
        ax.errorbar(a, y - 0.13, xerr=as_, fmt="o", ms=6, color=BLUE, mec="white", mew=1, ecolor=BLUE, elinewidth=1, capsize=0, zorder=4)
    ax.set_title(title, loc="left", fontsize=9, color=INK, fontweight="bold")
    ax.set_xlim(40, 100)
    ax.set_xlabel("Sample F1 (%), mean \u00b1 SD over seeds")
    ax.grid(axis="x", color=GRID, lw=0.6, zorder=0)
    ax.tick_params(axis="y", length=0)
axes[0].set_yticks(ys, [NAME[m] for m in MODELS])
axes[0].set_ylim(-0.6, len(MODELS) + 0.1)
h = [plt.Line2D([], [], marker="o", ls="", color=GREY, mec="white", ms=6, label="Base"),
     plt.Line2D([], [], marker="o", ls="", color=BLUE, mec="white", ms=6, label="SP+MTD")]
fig.legend(handles=h, loc="upper right", ncol=2, frameon=False, bbox_to_anchor=(0.99, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.95))
for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig_shift.{ext}", dpi=200)
plt.close(fig)

# ---- Figure: thresholds, hard vs soft BERT --------------------------------------------------
T = pd.read_csv(A / "threshold_curves.csv")
T = T[(T.model == "bert") & (T.set == "heldout")]
tau = S[(S.model == "bert") & (S.set == "heldout")].set_index("config").tau_mean
fig, axes = plt.subplots(1, 2, figsize=(7.1, 2.5))
for c, col, lab in [("base", BLUE, "Hard labels"), ("soft", ORANGE, "Soft targets")]:
    t = T[T.config == c].sort_values("thr")
    for ax, k in zip(axes, ["F1", "DDsize"]):
        ax.plot(t.thr, t[k], color=col, lw=2, label=lab)
        r = t.iloc[(t.thr - tau[c]).abs().argmin()]
        ax.plot(r.thr, r[k], "o", color=col, ms=6, mec="white", mew=1.5, zorder=5)
axes[0].set_ylabel("Sample F1 (%)")
axes[1].set_ylabel("Pathologies predicted")
axes[1].axhline(9.3, color=INK2, lw=1, ls=":")
axes[1].text(0.95, 9.6, "reference: 9.3", ha="right", va="bottom", color=INK2, fontsize=7)
for ax, ttl in zip(axes, ["Set overlap with the reference", "Differential size"]):
    ax.set_xlabel("Decision threshold")
    ax.set_title(ttl, loc="left", fontsize=9, color=INK, fontweight="bold")
    ax.grid(color=GRID, lw=0.6)
    ax.set_xlim(0, 0.96)
axes[0].legend(frameon=False, loc="center right")
fig.text(0.99, 0.01, "Dots: threshold chosen on the validation set. BERT, held-out test set, mean over seeds.",
         ha="right", va="bottom", color=INK2, fontsize=7)
fig.tight_layout(rect=(0, 0.05, 1, 1))
for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig_threshold.{ext}", dpi=200)
plt.close(fig)
print("wrote", OUT)
