"""Builds the results tables from results/analysis (run analyze.py first).
Writes LaTeX to manuscript/results_tables.tex and a readable preview to results/analysis/tables_preview.md.
All encoder numbers: validation-chosen threshold, mean +- SD over seeds."""
import json
import pandas as pd
from common import RES

A = RES / "analysis"
OUT_TEX = RES.parent / "manuscript" / "results_tables.tex"; OUT_TEX.parent.mkdir(parents=True, exist_ok=True)
OUT_MD = A / "tables_preview.md"

S = pd.read_csv(A / "summary.csv")
S = S[S.thr == "tval"]
P = pd.read_csv(A / "paired_tests.csv")
C = pd.read_csv(A / "classical.csv")
CS = json.load(open(A / "classical_shifted.json"))

MODELS = ["bert", "distilbert", "roberta", "bdsbert", "modernbert", "bcmodernbert", "deberta"]
NAME = {"bert": "BERT", "distilbert": "DistilBERT", "roberta": "RoBERTa", "bdsbert": "BioDischargeSummaryBERT",
        "modernbert": "ModernBERT", "bcmodernbert": "BioClinical ModernBERT", "deberta": "DeBERTa-v3"}
CFG = {"base": "Base", "sp": "+SP", "mtd": "+MTD", "spmtd": "+SP+MTD", "soft": "Soft targets"}
CLS = {"codes_lr": "LR on evidence codes", "codes_gbm": "GBM on evidence codes",
       "tfidf_lr": "TF-IDF + LR", "tfidf_svm": "TF-IDF + linear SVM"}

tex, md = [], []


def get(model, cfg, st, sub="all"):
    r = S[(S.model == model) & (S.config == cfg) & (S.set == st) & (S["sub"] == sub)]
    return None if r.empty else r.iloc[0]


def cell(r, m, d=2, sd=True, latex=True):
    if r is None or pd.isna(r[f"{m}_mean"]):
        return "--"
    v = f"{r[f'{m}_mean']:.{d}f}"
    if sd and r["n_seeds"] > 1 and not pd.isna(r[f"{m}_std"]):
        s = f"{r[f'{m}_std']:.{d}f}"
        v = f"{v}\\,$\\pm$\\,{s}" if latex else f"{v} ± {s}"
    return v


def holm_sig(family, a, b, metric):
    r = P[(P.family == family) & (P.a == a) & (P.b == b) & (P.metric == metric)]
    if r.empty:
        return ""
    return "$^{\\dagger}$" if r.iloc[0].p_holm < 0.05 else ""


def table(label, caption, head, rows, note, groups=None):
    """rows: lists of LaTeX cells; None draws a \\midrule. groups: [(title, n_columns), ...] for an
    extra header row above head, starting after the first two columns."""
    spec = "ll" + "c" * (len(head) - 2)
    t = [f"\\begin{{table}}[htbp]\n\\centering\n\\caption{{{caption}}}\\label{{{label}}}",
         "\\footnotesize\\setlength{\\tabcolsep}{3pt}",
         f"\\resizebox{{\\textwidth}}{{!}}{{%\n\\begin{{tabular}}{{{spec}}}\n\\toprule",
         " & ".join(head) + " \\\\\n\\midrule"]
    if groups:
        g, c, rules = ["", ""], 3, []
        for name, n in groups:
            g.append(f"\\multicolumn{{{n}}}{{c}}{{{name}}}"); rules.append(f"\\cmidrule(lr){{{c}-{c + n - 1}}}"); c += n
        t.insert(3, " & ".join(g) + " \\\\ " + "".join(rules))
    for r in rows:
        t.append("\\midrule" if r is None else " & ".join(r) + " \\\\")
    t.append("\\bottomrule\n\\end{tabular}}")
    t.append(f"\\par\\smallskip\\parbox{{\\textwidth}}{{\\scriptsize {note}}}\n\\end{{table}}\n")
    tex.append("\n".join(t))
    # markdown preview
    clean = lambda x: (x.replace("\\,$\\pm$\\,", " ± ").replace("$^{\\dagger}$", " †").replace("\\textbf{", "")
                        .replace("}", "").replace("\\%", "%").replace("$", "").replace("\\", ""))
    md.append(f"### {label}: {clean(caption)}\n")
    md.append("| " + " | ".join(clean(h) for h in head) + " |")
    md.append("|" + "---|" * len(head))
    for r in rows:
        if r is not None:
            md.append("| " + " | ".join(clean(c) for c in r) + " |")
    md.append(f"\n{clean(note)}\n")


def seeds_note():
    n = S[S.set == "heldout"].n_seeds
    return f"{int(n.min())}" if n.min() == n.max() else f"{int(n.min())}--{int(n.max())}"


# ---- Table 1: in-distribution held-out test set --------------------------------------------
head = ["Model", "Setup", "F1", "Hamming loss", "Macro-F1", "GTD", "Top-5", "DD size", "Seeds"]
rows = []
for m in MODELS:
    for c in (["base", "sp", "mtd", "spmtd", "soft"] if m == "bert" else ["base", "sp", "mtd", "spmtd"]):
        r = get(m, c, "heldout")
        if r is None:
            continue
        rows.append([NAME[m] if c == "base" else "", CFG[c], cell(r, "F1"), cell(r, "HL"), cell(r, "macroF1"),
                     cell(r, "GTD"), cell(r, "top5"), cell(r, "DDsize"), str(int(r.n_seeds))])
    rows.append(None)
for k, nm in CLS.items():
    r = C[(C.model == k) & (C["sub"] == "all")]
    r = r[r.thr == "tval"] if (r.thr == "tval").any() else r
    if r.empty:
        continue
    r = r.iloc[0]
    rows.append([nm, "--", f"{r.F1:.2f}", f"{r.HL:.2f}", f"{r.macroF1:.2f}", f"{r.GTD:.2f}", f"{r.top5:.2f}",
                 f"{r.DDsize:.2f}", "1"])
table("tab:main", "Results on the held-out DDXPlus test set (4,836 patients).", head, rows,
      "F1: sample-averaged F1 (\\%). Hamming loss in \\% of label decisions. GTD: share of patients whose "
      "reference pathology is in the predicted differential. Top-5: reference pathology among the five "
      "highest scores. DD size: mean number of pathologies predicted. Encoders: mean\\,$\\pm$\\,SD over "
      f"seeds ({seeds_note()} per row) at the threshold chosen on the validation set. SP: sequence "
      "paraphrasing; MTD: medical term diversification; soft targets: trained on the DDXPlus differential "
      "probabilities.")

# ---- Table 2: robustness to changed wording -------------------------------------------------
SETS = [("heldout", "Held-out"), ("typo", "Typos"), ("nohist", "No history"), ("terms", "Synonyms"),
        ("paragraph", "Paragraph"), ("reworded", "Reworded"), ("notes", "Clinician-style notes")]
head = ["Model", "Setup"] + [s[1] for s in SETS]
rows = []
for m in MODELS:
    for c in ["base", "spmtd"]:
        rr = [get(m, c, s) for s, _ in SETS]
        if all(x is None for x in rr):
            continue
        rows.append([NAME[m] if c == "base" else "", CFG[c]] +
                    [cell(x, "F1", 1) for x in rr])
rows.append(None)
for k in ("tfidf_lr", "tfidf_svm"):
    hv = C[(C.model == k) & (C["sub"] == "all")]
    hv = hv[hv.thr == "tval"] if (hv.thr == "tval").any() else hv
    v = {s: CS[k].get(s, {}).get("F1") for s, _ in SETS}
    v["heldout"] = hv.iloc[0].F1 if not hv.empty else None
    rows.append([CLS[k], "--"] + [("--" if v[s] is None else f"{v[s]:.1f}") for s, _ in SETS])
table("tab:shift", "Sample F1 (\\%) when the wording of the test reports changes.", head, rows,
      "Each column is the held-out patients' reports rewritten in one way (Table~\\ref{tab:testsets}); "
      "Reworded and clinician-style notes are written by local language models and share no sentence "
      "templates with training. Encoders: mean\\,$\\pm$\\,SD over seeds, validation threshold.")

# ---- Table 3: external clinical cases -------------------------------------------------------
head = ["Model", "Setup", "MedCase top-1", "MedCase top-5", "Strict top-5", "Strict, unnamed top-5",
        "Symptom2Disease top-1", "Symptom2Disease top-5"]
rows = []
for m in MODELS:
    for c in ["base", "spmtd"]:
        a, s, u, d = (get(m, c, "medcase", "all"), get(m, c, "medcase", "strict"),
                      get(m, c, "medcase", "strict_unnamed"), get(m, c, "s2d"))
        if a is None and d is None:
            continue
        rows.append([NAME[m] if c == "base" else "", CFG[c], cell(a, "top1", 1), cell(a, "top5", 1),
                     cell(s, "top5", 1), cell(u, "top5", 1), cell(d, "top1", 1), cell(d, "top5", 1)])
rows.append(None)
for k in ("tfidf_lr", "tfidf_svm"):
    mc, sd = CS[k].get("medcase", {}), CS[k].get("s2d", {})
    f = lambda x: "--" if x is None else f"{x:.1f}"
    rows.append([CLS[k], "--", "--", f(mc.get("top5")), "--", "--", "--", f(sd.get("top5"))])
table("tab:external", "Accuracy (\\%) on external case descriptions.", head, rows,
      "MedCase: 428 published case reports mapped to the 49 DDXPlus pathologies (strict: 363 with an exact "
      "match; unnamed: strict cases whose text does not name the diagnosis). Symptom2Disease: 200 patient-written "
      "symptom descriptions for four pathologies. Top-$k$: the reference pathology is among the $k$ highest "
      "scores. Encoders: mean\\,$\\pm$\\,SD over seeds.")

# ---- Table 4: SP / MTD ablation with paired tests -------------------------------------------
ASETS = [("heldout", "Held-out"), ("terms", "Synonyms"), ("reworded", "Reworded"), ("notes", "Notes")]
head = ["Model", "Setup"] + [s[1] for s in ASETS]
rows = []
for m in ["bert", "distilbert", "roberta", "bdsbert"]:
    for c in ["base", "sp", "mtd", "spmtd"]:
        cells = []
        for s, _ in ASETS:
            r = get(m, c, s)
            v = cell(r, "F1", 1)
            if c != "base" and r is not None:
                v += holm_sig(f"config_vs_base:{s}", f"{m}_{c}", f"{m}_base", "F1")
            cells.append(v)
        rows.append([NAME[m] if c == "base" else "", CFG[c]] + cells)
    rows.append(None)
rows = rows[:-1]
table("tab:ablation", "Effect of the two augmentation modules on sample F1 (\\%).", head, rows,
      "$^{\\dagger}$: differs from the same model's Base setup after Holm correction (paired two-level "
      "bootstrap over seeds and patients, $p<0.05$). Mean\\,$\\pm$\\,SD over seeds, validation threshold.")

# ---- Table 5: seen vs unseen symptom sets ---------------------------------------------------
head = ["Model", "Setup", "Seen F1", "Unseen F1", "Seen top-5", "Unseen top-5"]
rows = []
for m in MODELS:
    r1, r2 = get(m, "base", "heldout", "seen"), get(m, "base", "heldout", "unseen")
    if r1 is None:
        continue
    rows.append([NAME[m], "Base", cell(r1, "F1"), cell(r2, "F1"), cell(r1, "top5", 1), cell(r2, "top5", 1)])
for k in CLS:
    r = C[C.model == k]
    r = r[r.thr == "tval"] if (r.thr == "tval").any() else r
    a, b = r[r["sub"] == "seen"], r[r["sub"] == "unseen"]
    if a.empty:
        continue
    rows.append([CLS[k], "--", f"{a.iloc[0].F1:.2f}", f"{b.iloc[0].F1:.2f}", f"{a.iloc[0].top5:.1f}", f"{b.iloc[0].top5:.1f}"])
table("tab:overlap", "Held-out results split by whether the patient's exact symptom set occurs in training.",
      head, rows,
      "Seen: test patients whose full set of evidences also occurs for a training patient (20.6\\% of the test "
      "set); unseen: all others.")

# ---- Table 6: open LLM vs encoders on the same cases (llm_compare.py) -----------------------
LC = A / "llm_compare.csv"
if LC.exists():
    L = pd.read_csv(LC)
    WHO = [("LLM zeroshot", "Qwen3-14B", "Zero-shot"), ("LLM fewshot", "Qwen3-14B", "3-shot"),
           ("bert_base", "BERT", "Base"), ("bert_spmtd", "BERT", "+SP+MTD"), ("bert_soft", "BERT", "Soft targets"),
           ("roberta_spmtd", "RoBERTa", "+SP+MTD"), ("deberta_spmtd", "DeBERTa-v3", "+SP+MTD")]
    COLS = [("heldout", "all", "top1"), ("heldout", "all", "top5"), ("heldout", "all", "F1"),
            ("notes", "all", "top1"), ("notes", "all", "top5"), ("notes", "all", "F1"),
            ("medcase", "all", "top1"), ("medcase", "all", "top5"), ("medcase", "strict_unnamed", "top5"),
            ("s2d", "all", "top1"), ("s2d", "all", "top5")]
    head = ["Model", "Setup", "Top-1", "Top-5", "F1", "Top-1", "Top-5", "F1", "Top-1", "Top-5", "Unnamed",
            "Top-1", "Top-5"]
    groups = [("Held-out (300)", 3), ("Clinician-style notes", 3), ("MedCase", 3), ("Symptom2Disease", 2)]
    rows = []
    for w, nm, cf in WHO:
        r = [nm, cf]
        for st, sub, k in COLS:
            v = L[(L.who == w) & (L.set == st) & (L["sub"] == sub)]
            r.append("--" if v.empty else f"{v.iloc[0][k]:.1f}")
        rows.append(r)
    table("tab:llm", "An open LLM without fine-tuning against fine-tuned encoders on the same cases (\\%).",
          head, rows,
          "Held-out: the same random sample of 300 test patients for all rows. Notes: all 490 clinician-style notes. "
          "MedCase: 428 cases; Unnamed: top-5 on the 259 strict cases whose text does not name the diagnosis. S2D: Symptom2Disease. "
          "The LLM lists up to ten of the 49 pathologies in order; all listed pathologies count as predicted. "
          "Encoders: per-patient results averaged over seeds, validation threshold.", groups)

OUT_TEX.write_text("% generated by scripts/make_tables.py -- do not edit by hand\n"
                   "% needs \\usepackage{booktabs,graphicx}\n\n" + "\n".join(tex), encoding="utf-8")
OUT_MD.write_text("# Results tables (preview)\n\n" + "\n".join(md), encoding="utf-8")
print("wrote", OUT_TEX, "and", OUT_MD)
