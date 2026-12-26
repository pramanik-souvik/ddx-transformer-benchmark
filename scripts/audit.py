import json, numpy as np
from collections import Counter
from common import *
from build_data import EV
d = {s: load(s) for s in ("train","val","test")}; out = {}
key = lambda r: (r["age"], r["sex"], tuple(sorted(r["evidences"]))); ev = lambda r: tuple(sorted(r["evidences"]))
tk, te, tt = {key(r) for r in d["train"]}, {ev(r) for r in d["train"]}, {r["text"] for r in d["train"]}
for s in ("val","test"):
    out[s] = dict(n=len(d[s]), exact_report_in_train=sum(r["text"] in tt for r in d[s]), same_evidence_set_in_train=sum(ev(r) in te for r in d[s]))
# nearest training patient by evidence-set Jaccard similarity
import scipy.sparse as sp
voc = {e:i for i,e in enumerate(sorted({e for r in d["train"]+d["test"] for e in r["evidences"]}))}
def mat(rows):
    ii = [i for i,r in enumerate(rows) for _ in set(r["evidences"])]; jj = [voc[e] for r in rows for e in set(r["evidences"])]
    return sp.csr_matrix((np.ones(len(ii),np.float32),(ii,jj)),(len(rows),len(voc)))
A, B = mat(d["test"]), mat(d["train"]); sb = np.asarray(B.sum(1)).ravel(); best=[]; nn=[]
for i in range(0, A.shape[0], 400):
    a = A[i:i+400]; I = (a@B.T).toarray(); J = I/(np.asarray(a.sum(1))+sb-I); best += list(J.max(1)); nn += list(J.argmax(1))
best = np.array(best); Y,S,g = targets(d["test"]); Yt,_,gt = targets(d["train"])
out["test_nearest_train_jaccard"] = dict(mean=round(best.mean(),3), median=round(float(np.median(best)),3), **{f"share>={t}":round(float((best>=t).mean()),3) for t in (.7,.8,.9,1)})
N = Yt[nn]; tp=(N*Y).sum(1); out["copy_nearest_patient_sampleF1"] = round(float((2*tp/(N.sum(1)+Y.sum(1))).mean()*100),2)
# reference differentials
rank = [([x[0] for x in sorted(r["ddx"], key=lambda z:-z[1])]+[None]).index(r["pathology"]) if r["pathology"] in {x[0] for x in r["ddx"]} else 999 for r in d["test"]]
rank = np.array(rank); sz = Y.sum(1)
out["reference_ddx"] = dict(mean_size=round(float(sz.mean()),2), median=float(np.median(sz)), max=float(sz.max()), share_over_5=round(float((sz>5).mean()),3),
   gt_in_ddx=round(float((rank<999).mean()*100),2), gt_rank1=round(float((rank==0).mean()*100),2), gt_in_top5_by_reference_prob=round(float((rank<5).mean()*100),2),
   expected_top5_if_order_random=round(float(np.minimum(5/sz,1).mean()*100),2), min_prob=round(float(S[S>0].min()),4), share_labels_prob_below_0_05=round(float((S[S>0]<.05).mean()),3))
u = Counter(e.partition("_@_")[0] for r in d["train"] for e in r["evidences"]); out["evidences_used_in_train"] = len(u)
out["report_lines_equal_evidences"] = all(r["text"].count("\n- ")==len(r["evidences"]) for s in d for r in d[s])
s = json.dumps(out, indent=1, default=float); open(RES/"audit.json","w").write(s); print(s)
