"""Puts the open-LLM baseline next to the encoders on exactly the same cases.
LLM answers come from results/llm/*.jsonl (llm_baseline.py); encoders from results/encoders/*.npz at the
validation-chosen threshold, averaged over seeds. Held-out and reworded use the same 300-patient sample as the LLM.
Also: MedCase strict / strict-unnamed subsets for the LLM, and a patient bootstrap of LLM minus encoder.
Writes results/analysis/llm_compare.csv and llm_vs_encoder.csv. Usage: python llm_compare.py"""
import re, numpy as np, pandas as pd
from common import RES, LABELS, L2I, json, load, targets
from llm_baseline import sets, to_labels, OUT as LLM

GRID = np.round(np.r_[.01, .02, .03, .04, np.arange(.05, .951, .05)], 2)
sig = lambda z: 1 / (1 + np.exp(-z.astype(np.float32)))
S = sets(None)
te = load("test"); idx = np.sort(np.random.default_rng(117).choice(len(te), 300, replace=False))
N = [json.loads(x) for x in open(RES.parent / "data" / "processed" / "clinician_notes.jsonl", encoding="utf8")]
MC = json.load(open(RES.parent / "data" / "external" / "medcase.json", encoding="utf8"))
strict = np.array([q["tier"] == "strict" for q in MC]); named = np.array([q["names_diagnosis"] for q in MC])
Yv, _, gv = targets(load("val"))
ROWS = {"heldout": idx, "reworded": idx, "notes": slice(None), "medcase": slice(None), "s2d": slice(None)}
SUBS = {"medcase": {"all": np.ones(len(MC), bool), "strict": strict, "strict_unnamed": strict & ~named}}


def pp(P, Y, g, thr):
    H = P >= thr; Yb = Y > 0; tp = (H & Yb).sum(1); n = np.arange(len(g)); o = np.argsort(-P, 1, kind="stable")
    return pd.DataFrame(dict(F1=2 * tp / np.maximum(H.sum(1) + Yb.sum(1), 1), GTD=H[n, g], top1=o[:, 0] == g,
                             top5=(o[:, :5] == g[:, None]).any(1), DDsize=H.sum(1))).astype(float)


def llm_scores(mode, name, Y):
    P = np.zeros_like(Y)
    for line in open(LLM / f"{mode}_{name}.jsonl", encoding="utf8"):
        r = json.loads(line)
        for k, l in enumerate(to_labels(r["raw"] or [])[0]): P[r["i"], L2I[l]] = 1 - k / 20
    return P


per = {}   # (who, set) -> per-patient DataFrame (encoders: averaged over seeds)
for mode in ("zeroshot", "fewshot"):
    for name, (_, Y, g) in S.items(): per[("LLM " + mode, name)] = pp(llm_scores(mode, name, Y), Y, g, 0.5)
runs = {}
for f in sorted((RES / "encoders").glob("*.npz")):
    m = re.fullmatch(r"(\w+?)_(base|spmtd|soft)_(\d+)", f.stem)
    if m: runs.setdefault(f"{m[1]}_{m[2]}", []).append(f)
for key, fs in runs.items():
    acc = {}
    for f in fs:
        z = np.load(f); Pv = sig(z["val"])
        thr = GRID[int(np.argmax([pp(Pv, Yv, gv, t).F1.mean() for t in GRID]))]
        for name, (_, Y, g) in S.items():
            acc.setdefault(name, []).append(pp(sig(z[name])[ROWS[name]], Y, g, thr))
    for name, L in acc.items(): per[(key, name)] = sum(L) / len(L)

rows = []
for (who, name), d in per.items():
    for sub, mask in SUBS.get(name, {"all": np.ones(len(d), bool)}).items():
        rows.append(dict(who=who, set=name, sub=sub, n=int(mask.sum()), **d[mask].mean().mul(100).round(2).to_dict()))
R = pd.DataFrame(rows); R["DDsize"] /= 100; R.to_csv(RES / "analysis" / "llm_compare.csv", index=False)

# LLM few-shot minus each encoder, patient bootstrap (2,000 resamples) on top-1 and top-5
rng = np.random.default_rng(117); out = []
for name in S:
    a = per[("LLM fewshot", name)]
    for key in ("bert_base", "bert_spmtd", "bert_soft", "roberta_spmtd", "deberta_spmtd"):
        if (key, name) not in per: continue
        b = per[(key, name)]; n = len(a); B = rng.integers(0, n, (2000, n))
        for k in ("top1", "top5", "F1"):
            d = (a[k].values - b[k].values) * 100; bs = d[B].mean(1)
            out.append(dict(set=name, encoder=key, metric=k, diff=round(d.mean(), 2),
                            lo=round(np.percentile(bs, 2.5), 2), hi=round(np.percentile(bs, 97.5), 2)))
pd.DataFrame(out).to_csv(RES / "analysis" / "llm_vs_encoder.csv", index=False)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 200)
print(R[R.who.str.startswith("LLM") | R.who.isin(["bert_base", "bert_spmtd", "bert_soft", "roberta_spmtd", "deberta_spmtd", "bcmodernbert_base"])]
      .pivot_table(index="who", columns=["set", "sub"], values="top5"))
print(R[R.who.str.startswith("LLM") | R.who.isin(["bert_base", "bert_spmtd", "bert_soft"])].pivot_table(index="who", columns=["set", "sub"], values="top1"))
print(R[R.who.str.startswith("LLM") | R.who.isin(["bert_base", "bert_spmtd", "bert_soft"])].pivot_table(index="who", columns=["set", "sub"], values="F1"))
print(pd.DataFrame(out).to_string())
