"""Fig. 1, study overview (replaces the first version's Schematic_Diagram.png).
Drawn at the template's text width (372 pt = 13.1 cm) so the text prints at 7.5-8.5 pt without scaling.
A more detailed 18-cm version: make_schematic_detailed.py.
Writes manuscript/figures/fig_schematic.(pdf|png). Usage: python make_schematic.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from common import RES

OUT = RES.parent / "manuscript" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
INK, INK2 = "#191919", "#666666"
BLUE, BLUE_T, ORANGE_T, GREY_T = "#257de0", "#e8f1fc", "#fdeee6", "#f2f2f2"
plt.rcParams.update({"font.family": "Arial", "font.size": 7.5, "pdf.fonttype": 42})

W, H, WIDTH_IN = 100, 66, 372 / 72
fig = plt.figure(figsize=(WIDTH_IN, WIDTH_IN * H / W)); ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
DY = 3.3   # line spacing in axis units


def box(x, y, w, h, fill="white", edge="none", lw=0.9, r=1.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fill, ec=edge, lw=lw))


def panel(x, y, w, h, n, title):
    box(x, y, w, h, edge=BLUE, lw=1.1)
    ax.text(x + 1.6, y + h - 3, f"{n}  {title}", fontsize=8.5, fontweight="bold", color=INK, va="center")


def lines(x, y, items, bold_first=False, size=7.5):
    for i, t in enumerate(items):
        ax.text(x, y - i * DY, t, fontsize=size, color=INK, va="center",
                fontweight="bold" if (bold_first and i == 0) else "normal")


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=8, lw=1.1, color=INK2))


# ---- 1. Reports -----------------------------------------------------------------------------
panel(1, 26, 31, 39, "1", "Reports")
box(3, 49.5, 27, 10.5, GREY_T); lines(4.3, 57.5, ["DDXPlus record", "age, sex, evidences,", "differential (49 diseases)"], True)
arrow(16.5, 49.2, 16.5, 46.3)
box(3, 36.5, 27, 9.5, BLUE_T); lines(4.3, 43.6, ["Sentence templates", "\u201cI have a fever.\u201d"], True)
arrow(16.5, 36.2, 16.5, 33.3)
box(3, 28, 27, 5, GREY_T); lines(4.3, 30.5, ["Patient report"], True)

# ---- 2. Training data -----------------------------------------------------------------------
panel(34.5, 26, 31, 39, "2", "Training data")
rows = [("Base", "unmodified"), ("SP", "paraphrased sentences"), ("MTD", "related location terms"),
        ("SP+MTD", "both"), ("Soft targets", "differential probabilities")]
y = 58.3
for name, desc in rows:
    ax.text(36.3, y, name, fontsize=7.5, fontweight="bold", color=INK, va="center")
    ax.text(37.6, y - DY, desc, fontsize=7.5, color=INK, va="center"); y -= 2 * DY - 0.1

# ---- 3. Models ------------------------------------------------------------------------------
panel(68, 26, 31, 39, "3", "Models")
lines(69.8, 57.5, ["7 fine-tuned encoders", "BERT family, ModernBERT,", "DeBERTa-v3"], True)
lines(69.8, 44.5, ["Baselines", "TF-IDF, boosting on codes", "Qwen3-14B, no fine-tuning"], True)
box(69.8, 28, 27.4, 5, BLUE_T); lines(71, 30.5, ["output: ranked differential"], size=7.2)

arrow(32.2, 45.5, 34.3, 45.5); arrow(65.7, 45.5, 67.8, 45.5)

# ---- 4. Evaluation --------------------------------------------------------------------------
panel(1, 1, 98, 21.5, "4", "Evaluation")
arrow(83.5, 25.8, 83.5, 22.7)
for x, fill, items in [(3, BLUE_T, ["DDXPlus test set", "4,836 patients", "seen / unseen split"]),
                       (35.2, BLUE_T, ["Changed wording", "typos, synonyms, rewording,", "clinician-style notes"]),
                       (67.4, ORANGE_T, ["External real text", "428 case reports,", "200 patient descriptions"])]:
    box(x, 3, 29.6, 13.8, fill); lines(x + 1.3, 14, items, True)

for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig_schematic.{ext}", dpi=300)
print("wrote", OUT / "fig_schematic.pdf")
