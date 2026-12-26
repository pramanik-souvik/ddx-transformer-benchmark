"""Fig. 2, conversion of a DDXPlus record into a patient report (replaces DDXPlus_Data_Conversion.png).
Uses a real DDXPlus training patient (the one shown in the first version) and writes its report with the
same code that built the training data, so the figure shows exactly what the models read.
Drawn at the template's text width (372 pt). Writes manuscript/figures/fig_conversion.(pdf|png)."""
import ast, json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from common import RES

ROOT = RES.parent; OUT = ROOT / "manuscript" / "figures"; OUT.mkdir(parents=True, exist_ok=True)
src = (ROOT / "scripts" / "build_data.py").read_text(encoding="utf8")
g = {"__file__": str(ROOT / "scripts" / "build_data.py")}; exec(src[:src.index("def balanced")], g)   # templates only
EVJ = json.load(open(ROOT / "data" / "ddxplus" / "release_evidences.json", encoding="utf8"))

# the patient of the first version's figure: train split, age 18, male, 19 evidences
WANT = sorted(['E_48', 'E_50', 'E_53', 'E_54_@_V_161', 'E_54_@_V_183', 'E_55_@_V_89', 'E_55_@_V_108', 'E_55_@_V_167',
               'E_56_@_4', 'E_57_@_V_123', 'E_58_@_3', 'E_59_@_3', 'E_77', 'E_79', 'E_91', 'E_97', 'E_201',
               'E_204_@_V_10', 'E_222'])
P = None
for ch in pd.read_csv(ROOT / "data" / "ddxplus" / "train.csv", chunksize=200000):
    c = ch[(ch.AGE == 18) & (ch.SEX == "M")]
    for _, r in c.iterrows():
        if sorted(ast.literal_eval(r.EVIDENCES)) == WANT: P = r; break
    if P is not None: break
ev = ast.literal_eval(P.EVIDENCES); ddx = ast.literal_eval(P.DIFFERENTIAL_DIAGNOSIS)
report = g["report"](P.SEX, int(P.AGE), ev).rstrip("\n").split("\n")
full = len(report)
head = report[0].split(" described"); report = [head[0], "described" + head[1]] + report[1:]   # wrap the header only

INK, INK2 = "#191919", "#666666"
BLUE, BLUE_T, ORANGE_T, GREY_T = "#257de0", "#e8f1fc", "#fdeee6", "#f2f2f2"
plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
W, H = 372, 404                       # points
fig = plt.figure(figsize=(W / 72, H / 72)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")


def box(x, y, w, h, fill="white", edge="none", lw=0.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=5", fc=fill, ec=edge, lw=lw))


def title(x, y, t): ax.text(x, y, t, fontsize=8.5, fontweight="bold", color=INK, va="top")


def text(x, y, t, size=7, color=INK, bold=False, mono=False, **k):
    ax.text(x, y, t, fontsize=size, color=color, va="top", fontweight="bold" if bold else "normal",
            family="DejaVu Sans Mono" if mono else "Arial", **k)


def arrow(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=8, lw=1.1, color=INK2))


# ---- 1. record ------------------------------------------------------------------------------
y0 = H - 4
box(2, y0 - 62, W - 4, 62, edge=BLUE, lw=1.1)
title(10, y0 - 7, "1  DDXPlus record (structured)")
text(10, y0 - 22, f"AGE  {int(P.AGE)}     SEX  {P.SEX}", size=7, mono=True)
codes = ", ".join(sorted(ev, key=lambda e: int(e.split('_')[1])))
lines, cur = [], ""
for c in codes.split(", "):
    if len(cur) + len(c) + 2 > 74: lines.append(cur + ","); cur = c
    else: cur = c if not cur else cur + ", " + c
lines.append(cur)
text(10, y0 - 34, "EVIDENCES  " + lines[0], size=6.3, mono=True)
for i, l in enumerate(lines[1:]): text(10 + 6.3 * 0.6 * 11, y0 - 43 - 9 * i, l, size=6.3, mono=True)

# ---- 2. templates ---------------------------------------------------------------------------
arrow(W / 2, y0 - 63, W / 2, y0 - 72)
y1 = y0 - 74
box(2, y1 - 66, W - 4, 66, edge=BLUE, lw=1.1)
title(10, y1 - 7, "2  One sentence template per evidence")
ex = [("E_48", "Do you live with 4 or more people?", "Yes"),
      ("E_55_@_V_89", "Do you feel pain somewhere?", "forehead"),
      ("E_91", "Do you have a fever?", "Yes")]
for i, (code, q, a) in enumerate(ex):
    yy = y1 - 22 - 13.5 * i
    text(10, yy, code, size=6.3, mono=True)
    text(66, yy, f"{q}  {a}", size=6.8, color=INK2)
    text(222, yy, "\u2192", size=7, color=INK2)
    text(234, yy, g["sentence"](code), size=6.8)

# ---- 3. report and targets ------------------------------------------------------------------
arrow(W / 2, y1 - 67, W / 2, y1 - 76)
y2 = y1 - 78
hb = y2 - 2
box(2, 2, W - 4, hb, edge=BLUE, lw=1.1)
title(10, y2 - 7, "3  Report (model input)")
box(8, 8, 222, y2 - 24, BLUE_T)
for i, l in enumerate(report):
    bold = l.endswith(":") or l.startswith("Sex:")
    text(13, y2 - 27 - 8.55 * i, l, size=6.0, bold=bold)
title(240, y2 - 7, "Targets")
text(240, y2 - 24, "Differential", size=6.6, bold=True)
text(328, y2 - 24, "hard", size=6.6, bold=True, ha="right")
text(364, y2 - 24, "soft", size=6.6, bold=True, ha="right")
for i, (d, p) in enumerate(ddx):
    yy = y2 - 36 - 10.5 * i
    text(240, yy, d, size=6.6)
    text(328, yy, "1", size=6.6, ha="right"); text(364, yy, f"{p:.2f}", size=6.6, ha="right")
yy = y2 - 36 - 10.5 * len(ddx) - 3
text(240, yy, f"other {49 - len(ddx)} conditions", size=6.6, color=INK2)
text(328, yy, "0", size=6.6, ha="right", color=INK2); text(364, yy, "0", size=6.6, ha="right", color=INK2)
text(240, yy - 16, f"Ground-truth pathology: {P.PATHOLOGY}", size=6.6, color=INK2)

for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig_conversion.{ext}", dpi=300)
print("wrote", OUT / "fig_conversion.pdf", "| report lines:", full, "| pathology:", P.PATHOLOGY)
