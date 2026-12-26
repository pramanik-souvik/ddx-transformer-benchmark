"""Gradient boosting on evidence codes, age and sex; one binary model per disease, early stopping inside the training data."""
import json, time, numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as H
from common import *; from metrics import evaluate
d = {s: load(s) for s in ("train","val","test")}; T = {s: targets(d[s]) for s in d}; t = time.time()
voc = {e:i for i,e in enumerate(sorted({e for r in d["train"] for e in r["evidences"]}))}
def f(rows):
    M = np.zeros((len(rows), len(voc)+2), np.float32)
    for i,r in enumerate(rows):
        M[i,[voc[e] for e in r["evidences"] if e in voc]] = 1; M[i,-1] = r["age"]; M[i,-2] = r["sex"]=="M"
    return M
X = {s: f(d[s]) for s in d}; P = {s: np.zeros((len(d[s]), len(LABELS)), np.float32) for s in ("val","test")}
for j in range(len(LABELS)):
    m = H(max_iter=300, learning_rate=.1, early_stopping=True, validation_fraction=.1, n_iter_no_change=10, random_state=17).fit(X["train"], T["train"][0][:,j])
    for s in P: P[s][:,j] = m.predict_proba(X[s])[:,1]
    if j % 10 == 0: print(j, round(time.time()-t), "s", flush=True)
for s in P: np.save(RES/f"codes_gbm_{s}.npy", P[s])
o = evaluate(P["test"], T["test"][0], T["test"][2], per_class=True, labels=LABELS); json.dump(o, open(RES/"codes_gbm_test.json","w",encoding="utf8"), indent=1, ensure_ascii=False)
o.pop("per_disease"); print("codes_gbm", o, round(time.time()-t), "s")
