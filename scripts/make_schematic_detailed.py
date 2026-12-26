"""Detailed 18-cm version of Fig. 1 (for the journal figure upload if wanted); study overview (replaces the first version's Schematic_Diagram.png).
Writes manuscript/figures/fig_schematic.(pdf|png). Usage: python make_schematic.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from common import RES

OUT = RES.parent / "manuscript" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2, LINE = "#191919", "#666666", "#9c9c9c"
BLUE, BLUE_T, ORANGE_T, GREY_T = "#257de0", "#e8f1fc", "#fdeee6", "#f2f2f2"
plt.rcParams.update({"font.family": "Arial", "font.size": 7, "pdf.fonttype": 42})

W, H = 100, 72
fig = plt.figure(figsize=(7.1, 7.1 * H / W)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")


def box(x, y, w, h, fill="white", edge=LINE, lw=0.8, r=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fill, ec=edge, lw=lw))


def panel(x, y, w, h, n, title):
    box(x, y, w, h, edge=BLUE, lw=1.1)
    ax.text(x + 1.5, y + h - 2.2, f"{n}  {title}", fontsize=8.5, fontweight="bold", color=INK, va="center")


def lines(x, y, items, dy=2.35, size=7, color=INK, bold_first=False):
    for i, t in enumerate(items):
        ax.text(x, y - i * dy, t, fontsize=size, color=color, va="center",
                fontweight="bold" if (bold_first and i == 0) else "normal")


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9, lw=1.1, color=INK2))


# ---- 1. Reports ---------------------------------------------------------------------------
panel(1, 31, 31, 40, "1", "Patient reports")
box(3, 56, 27, 11, GREY_T, edge="none")
lines(4.2, 65, ["DDXPlus record", "age, sex, 223 possible evidences", "reference differential (49 conditions,",
                "with probabilities)"], bold_first=True)
arrow(16.5, 55.6, 16.5, 52.6)
box(3, 42.5, 27, 9.6, BLUE_T, edge="none")
lines(4.2, 50.2, ["One sentence template per evidence", "\u201cI have a fever.\u201d", "\u201cI feel pain in my [location].\u201d"],
      bold_first=True)
arrow(16.5, 42.1, 16.5, 39.4)
box(3, 32.5, 27, 6.5, GREY_T, edge="none")
lines(4.2, 37.2, ["Report: sex, age, medical history,", "symptoms (one line per evidence)"])

# ---- 2. Training data ---------------------------------------------------------------------
panel(34.5, 31, 31, 40, "2", "Training data (47,979 patients)")
cfg = [("Base", ["no modification"]),
       ("SP only", ["30% of reports: 40% of sentences paraphrased", "by a local LLM (training pool only)"]),
       ("MTD only", ["30% of reports: anatomical location terms", "replaced by related terms"]),
       ("SP+MTD", ["the same 30%: half SP, half MTD"]),
       ("Soft targets (BERT)", ["trained on the differential probabilities", "instead of 0/1 labels"])]
y = 66
for name, desc in cfg:
    ax.text(36.3, y, name, fontsize=7, fontweight="bold", color=INK, va="center"); y -= 2.25
    for d in desc:
        ax.text(37.6, y, d, fontsize=6.7, color=INK, va="center"); y -= 2.25
    y -= 0.9

# ---- 3. Models ----------------------------------------------------------------------------
panel(68, 31, 31, 40, "3", "Models")
lines(69.8, 65.5, ["Fine-tuned encoders", "BERT, DistilBERT, RoBERTa,", "Bio+Discharge Summary BERT,",
                   "ModernBERT, BioClinical ModernBERT,", "DeBERTa-v3"], bold_first=True)
box(69.8, 46.4, 27.4, 6.4, BLUE_T, edge="none")
lines(71, 51, ["49 sigmoid outputs; conditions above a", "validation-chosen threshold = differential"], size=6.7)
lines(69.8, 43.3, ["Baselines", "TF-IDF + logistic regression or SVM", "LR or gradient boosting on codes",
                   "Qwen3-14B, zero- and 3-shot,", "without fine-tuning"], bold_first=True)

arrow(32.2, 51, 34.3, 51); arrow(65.7, 51, 67.8, 51)

# ---- 4. Evaluation ------------------------------------------------------------------------
panel(1, 1, 98, 27.5, "4", "Evaluation")
arrow(83.5, 30.8, 83.5, 28.7)
groups = [(2.8, "DDXPlus held-out test set", BLUE_T,
           ["4,836 patients, same templates", "split: symptom set seen /", "unseen in training"]),
          (26.8, "Changed wording", BLUE_T,
           ["same patients: typos, no history,", "synonyms, one paragraph,", "reworded (withheld paraphrases)",
            "490 clinician-style notes"]),
          (50.8, "External real text", ORANGE_T,
           ["428 published case reports", "(MedCaseReasoning)", "200 patient-written descriptions",
            "(Symptom2Disease)"]),
          (74.8, "Metrics and statistics", GREY_T,
           ["sample F1, Hamming loss,", "macro-F1", "GTD with differential size,", "top-1 / top-5 accuracy",
            "3\u20135 seeds (97 runs), mean \u00b1 SD;", "paired bootstrap, Holm"])]
for x, title, fill, items in groups:
    box(x, 3, 22.5, 20.5, fill, edge="none")
    lines(x + 1.2, 21.2, [title] + items, dy=2.45, size=6.8, bold_first=True)

for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig_schematic_detailed.{ext}", dpi=250)
print("wrote", OUT / "fig_schematic_detailed.pdf")
