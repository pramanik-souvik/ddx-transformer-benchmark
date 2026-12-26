"""TF-IDF and evidence-code baselines on the identical splits."""
import sys, time, json, numpy as np, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from joblib import Parallel, delayed
from common import *; from metrics import evaluate
which = sys.argv[1]; d = {s: load(s) for s in ("train","val","test")}; T = {s: targets(d[s]) for s in d}; t = time.time()
if which == "codes_lr":
    voc = {e:i for i,e in enumerate(sorted({e for r in d["train"] for e in r["evidences"]}))}
    def f(rows):
        M = sp.lil_matrix((len(rows), len(voc)+2), dtype=np.float32)
        for i,r in enumerate(rows):
            for e in r["evidences"]:
                if e in voc: M[i,voc[e]] = 1
            M[i,-1] = r["age"]/100; M[i,-2] = r["sex"]=="M"
        return M.tocsr()
    X = {s: f(d[s]) for s in d}
else:
    v = TfidfVectorizer(ngram_range=(1,2), min_df=3, sublinear_tf=True, max_features=60000, token_pattern=r"(?u)\b\w+\b").fit([r["text"] for r in d["train"]])
    X = {s: v.transform([r["text"] for r in d[s]]) for s in d}
    # shifted and external text, scored with the same fitted model (same inputs as the encoders get)
    TS = json.load(open(DP/"test_sets.json", encoding="utf8")); NOTES = [json.loads(x) for x in open(DP/"clinician_notes.jsonl", encoding="utf8")]
    PRE = "The following is a list of medical history and symptoms described by a patient.\nSymptoms:\n"
    EXTRA = {k: TS[k] for k in TS if k != "heldout"}; EXTRA["notes"] = [q["text"] for q in NOTES]
    for k in ("medcase", "s2d"): EXTRA[k] = [PRE + q["text"] for q in json.load(open(ROOT/"data"/"external"/f"{k}.json", encoding="utf8"))]
    for k, txt in EXTRA.items(): X[k] = v.transform(txt)
sig = lambda z: 1/(1+np.exp(-z))
def fit(j):
    if which == "tfidf_svm":
        m = LinearSVC(C=1.0).fit(X["train"], T["train"][0][:,j]); z = m.decision_function(X["val"]).reshape(-1,1)
        c = LogisticRegression().fit(z, T["val"][0][:,j])   # Platt scaling on validation data
        return {s: c.predict_proba(m.decision_function(X[s]).reshape(-1,1))[:,1] for s in X if s != "train"}
    m = LogisticRegression(C=10, solver="liblinear").fit(X["train"], T["train"][0][:,j])
    return {s: m.predict_proba(X[s])[:,1] for s in X if s != "train"}
R = Parallel(n_jobs=int(sys.argv[2]) if len(sys.argv) > 2 else 6)(delayed(fit)(j) for j in range(len(LABELS)))
if which != "codes_lr":   # extra sets: save probabilities as one file, like the encoders' .npz
    np.savez_compressed(RES/f"{which}_shifted.npz", **{s: np.stack([r[s] for r in R],1).astype(np.float32) for s in R[0] if s not in ("val","test")})
for s in ("val","test"):
    P = np.stack([r[s] for r in R],1); np.save(RES/f"{which}_{s}.npy", P.astype(np.float32))
    if s == "test":
        o = evaluate(P, T[s][0], T[s][2], per_class=True, labels=LABELS); json.dump(o, open(RES/f"{which}_test.json","w",encoding="utf8"), indent=1, ensure_ascii=False)
        o.pop("per_disease"); print(which, o, round(time.time()-t), "s")
