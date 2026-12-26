"""Seed statistics, validation-chosen thresholds, seen/unseen split, bootstrap CIs and paired tests.
Reads results/encoders/*.npz (logits saved by train.py); writes results/analysis/. Safe to rerun at any time:
it uses whatever runs have finished. Usage: python analyze.py [--boot 2000]"""
import json, re, glob, argparse, collections, numpy as np, pandas as pd
from pathlib import Path
from common import *; from metrics import evaluate
ap = argparse.ArgumentParser(); ap.add_argument("--boot", type=int, default=2000); a = ap.parse_args()
OUT = RES/"analysis"; OUT.mkdir(exist_ok=True)
GRID = np.round(np.r_[.01, .02, .03, .04, np.arange(.05, .951, .05)], 2)   # low values matter for the Soft model, whose targets are probabilities
sig = lambda z: 1/(1+np.exp(-z.astype(np.float32)))

# ---------- labels ----------
tr, va, te = load("train"), load("val"), load("test")
Yv, _, gv = targets(va); Yt, _, gt = targets(te)
seen = np.array([tuple(sorted(r["evidences"])) in {tuple(sorted(q["evidences"])) for q in tr} for r in te])
N = [json.loads(x) for x in open(DP/"clinician_notes.jsonl", encoding="utf8")]; ni = np.array([q["i"] for q in N])
EXT = {k: json.load(open(ROOT/"data"/"external"/f"{k}.json", encoding="utf8")) for k in ("medcase","s2d")}
EG = {k: np.array([L2I[q["pathology"]] for q in v]) for k, v in EXT.items()}
MC = EXT["medcase"]; strict = np.array([q["tier"]=="strict" for q in MC]); named = np.array([q["names_diagnosis"] for q in MC])
# test sets and the rows/labels each uses; subsets are reported as separate rows
DIFF = {s: (slice(None), Yt, gt) for s in ("heldout","typo","nohist","terms","paragraph","reworded","reworded_paragraph")}
DIFF["notes"] = (slice(None), Yt[ni], gt[ni]); DIFF["notes_ref"] = (slice(None), Yt[ni], gt[ni])
SUB = {"heldout": {"seen": seen, "unseen": ~seen}, "reworded": {"seen": seen, "unseen": ~seen}}
EXTSUB = {"medcase": {"all": np.ones(len(MC), bool), "strict": strict, "strict_unnamed": strict & ~named},
          "s2d": {"all": np.ones(len(EG["s2d"]), bool)}}

def per_patient(P, Y, g, thr):
    """Per-patient sample F1, GTD hit, top-1/top-5 hit and differential size, for bootstrapping."""
    H = P >= thr; Yb = Y > 0; tp = (H & Yb).sum(1); n = np.arange(len(g)); o = np.argsort(-P, 1, kind="stable")
    return dict(F1=2*tp/np.maximum(H.sum(1)+Yb.sum(1),1), GTD=H[n,g].astype(float), top1=(o[:,0]==g).astype(float),
                top5=(o[:,:5]==g[:,None]).any(1).astype(float), DDsize=H.sum(1).astype(float))
def best_thr(Pv):
    f = [per_patient(Pv, Yv, gv, t)["F1"].mean() for t in GRID]; return float(GRID[int(np.argmax(f))])

# ---------- runs ----------
runs = []
for f in sorted((RES/"encoders").glob("*.npz")):
    m = re.fullmatch(r"(\w+?)_(base|sp|mtd|spmtd|soft)_(\d+)", f.stem)
    if m: runs.append((m[1], m[2], int(m[3]), f))
rows, curves, pp = [], [], collections.defaultdict(dict)   # pp[(model,config,set,sub,thrmode)][seed] = per-patient dict
for model, cfg, seed, f in runs:
    z = np.load(f); Pv = sig(z["val"]); tau = best_thr(Pv)
    for mode, t in (("t0.5", .5), ("tval", tau)):
        for s, (ix, Y, g) in DIFF.items():
            if s not in z.files: continue
            P = sig(z[s]); e = evaluate(P, Y, g, thr=t); rows.append(dict(model=model, config=cfg, seed=seed, set=s, sub="all", thr=mode, tau=t, **e))
            pp[(model,cfg,s,"all",mode)][seed] = per_patient(P, Y, g, t)
            for sub, mask in SUB.get(s, {}).items():
                e = evaluate(P[mask], Y[mask], g[mask], thr=t); rows.append(dict(model=model, config=cfg, seed=seed, set=s, sub=sub, thr=mode, tau=t, **e))
                pp[(model,cfg,s,sub,mode)][seed] = per_patient(P[mask], Y[mask], g[mask], t)
        for s, subs in EXTSUB.items():
            P = sig(z[s]); O = np.eye(len(LABELS))[EG[s]]
            for sub, mask in subs.items():
                e = evaluate(P[mask], O[mask], EG[s][mask], thr=t)
                rows.append(dict(model=model, config=cfg, seed=seed, set=s, sub=sub, thr=mode, tau=t, **{k: e[k] for k in ("GTD","GTD20","top1","top5","DDsize","DDsize20")}))
                pp[(model,cfg,s,sub,mode)][seed] = per_patient(P[mask], O[mask], EG[s][mask], t)
    for s in ("heldout","notes"):   # threshold curves for the supplementary figure
        P = sig(z[s]); _, Y, g = DIFF[s]
        for t in GRID:
            q = per_patient(P, Y, g, t); curves.append(dict(model=model, config=cfg, seed=seed, set=s, thr=t, **{k: float(v.mean()*(1 if k=="DDsize" else 100)) for k, v in q.items()}))
R = pd.DataFrame(rows); R.to_csv(OUT/"per_run.csv", index=False)
C = pd.DataFrame(curves).groupby(["model","config","set","thr"]).mean(numeric_only=True).drop(columns="seed").reset_index(); C.to_csv(OUT/"threshold_curves.csv", index=False)
MET = ["F1","HL","microF1","macroF1","GTD","GTD20","GTD95","top1","top5","DDsize","DDsize20","tau"]
g = R.groupby(["model","config","set","sub","thr"])
S = g[[m for m in MET if m in R]].agg(["mean","std"]); S.columns = [f"{a}_{b}" for a, b in S.columns]; S["n_seeds"] = g.size(); S = S.reset_index()

# ---------- bootstrap CIs on per-patient scores averaged over seeds ----------
rng = np.random.default_rng(117); BOOTIX = {}
def boot_idx(n):
    if n not in BOOTIX: BOOTIX[n] = rng.integers(0, n, (a.boot, n))
    return BOOTIX[n]
def seedavg(key, metric): return np.mean([d[metric] for d in pp[key].values()], 0)
ci = []
for key in pp:
    for metric in ("F1","GTD","top1","top5"):
        A = np.stack([d[metric] for d in pp[key].values()]); v = A.mean(0); I = boot_idx(len(v)); J = rng.integers(0, len(A), (a.boot, len(A)))
        b = np.array([A[J[k]].mean(0)[I[k]].mean() for k in range(a.boot)])*100   # seeds and patients resampled
        ci.append(dict(model=key[0], config=key[1], set=key[2], sub=key[3], thr=key[4], metric=metric, est=v.mean()*100, lo=np.percentile(b,2.5), hi=np.percentile(b,97.5)))
CI = pd.DataFrame(ci); CI.to_csv(OUT/"bootstrap_ci.csv", index=False)

# ---------- paired comparisons with Holm correction ----------
def paired(k1, k2, metric):
    s = sorted(set(pp[k1]) & set(pp[k2]))
    if not s: return None
    A = np.stack([pp[k1][x][metric] for x in s]); B = np.stack([pp[k2][x][metric] for x in s]); d = A.mean(0) - B.mean(0)
    # two-level bootstrap: resample seeds (paired by seed), then patients, so seed-to-seed spread widens the interval
    I = boot_idx(len(d)); J = rng.integers(0, len(s), (a.boot, len(s)))
    b = np.array([(A[J[k]].mean(0) - B[J[k]].mean(0))[I[k]].mean() for k in range(a.boot)]); p = min(1., 2*min((b <= 0).mean(), (b >= 0).mean()))
    return dict(diff=d.mean()*100, lo=np.percentile(b,2.5)*100, hi=np.percentile(b,97.5)*100, p=max(p, 1/a.boot), seeds=len(s))
def holm(df):
    if df.empty: return df
    o = np.argsort(df.p.values); m = len(o); adj = np.empty(m); run = 0
    for r, i in enumerate(o): run = max(run, min(1, (m-r)*df.p.values[i])); adj[i] = run
    df["p_holm"] = adj; return df
fam = []
MODELS = sorted({r[0] for r in runs}); SETS = ["heldout","typo","terms","reworded","notes"]
for s in SETS + ["medcase","s2d"]:
    metric = "F1" if s in SETS else "top5"; sub = "all"; out = []
    for m in MODELS:   # family 1: each modification against Base, within model
        for c in ("sp","mtd","spmtd"):
            r = paired((m,c,s,sub,"tval"), (m,"base",s,sub,"tval"), metric)
            if r: out.append(dict(family=f"config_vs_base:{s}", a=f"{m}_{c}", b=f"{m}_base", metric=metric, **r))
    for c in ("base","spmtd"):   # family 2: each model against BERT, same configuration
        for m in MODELS:
            if m == "bert": continue
            r = paired((m,c,s,sub,"tval"), ("bert",c,s,sub,"tval"), metric)
            if r: out.append(dict(family=f"model_vs_bert:{c}:{s}", a=f"{m}_{c}", b=f"bert_{c}", metric=metric, **r))
    df = pd.DataFrame(out)
    if not df.empty: fam += [holm(x.copy()) for _, x in df.groupby("family")]
T = pd.concat(fam) if fam else pd.DataFrame(); T.to_csv(OUT/"paired_tests.csv", index=False)

# ---------- classical baselines (held-out set only), same threshold rule ----------
cl = []
for k in ("codes_lr","tfidf_lr","tfidf_svm","codes_gbm"):
    if not (RES/f"{k}_val.npy").exists(): continue
    Pv, Pt = np.load(RES/f"{k}_val.npy"), np.load(RES/f"{k}_test.npy"); tau = best_thr(Pv)
    for mode, t in (("t0.5", .5), ("tval", tau)):
        cl.append(dict(model=k, sub="all", thr=mode, tau=t, **evaluate(Pt, Yt, gt, thr=t)))
        for sub, mask in SUB["heldout"].items(): cl.append(dict(model=k, sub=sub, thr=mode, tau=t, **evaluate(Pt[mask], Yt[mask], gt[mask], thr=t)))
pd.DataFrame(cl).to_csv(OUT/"classical.csv", index=False)

S.to_csv(OUT/"summary.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
v = S[(S.thr=="tval") & (S["sub"]=="all")].pivot_table(index=["model","config"], columns="set", values="F1_mean").round(2)
print("NOTE: with fewer than 3 seeds per arm, intervals understate seed variance.")
print(f"{len(runs)} runs; seeds per cell: {S.n_seeds.min()}-{S.n_seeds.max()}\nF1 (mean over seeds, validation threshold):"); print(v[[c for c in SETS if c in v]])
print("\nseen/unseen held-out F1:"); print(S[(S.set=="heldout") & (S.thr=="tval") & (S["sub"]!="all")].pivot_table(index=["model","config"], columns="sub", values="F1_mean").round(2))
if not T.empty: print("\nsignificant after Holm (p<0.05):"); print(T[T.p_holm < .05][["family","a","b","metric","diff","lo","hi","p_holm","seeds"]].round(3).to_string(index=False))
