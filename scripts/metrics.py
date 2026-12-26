"""Shared metrics. Hamming loss = wrong labels / (samples x labels)."""
import numpy as np
from sklearn.metrics import precision_recall_fscore_support as prf
def evaluate(P, Y, gt, thr=0.5, per_class=False, labels=None):
    """P: probabilities (n,49); Y: multi-hot differential; gt: index of true pathology."""
    H = P >= thr; Yb = Y > 0; n = np.arange(len(gt)); tp = (H & Yb).sum(1); ps, ts = H.sum(1), Yb.sum(1)
    p = np.where(ps > 0, tp/np.maximum(ps,1), 0); r = tp/np.maximum(ts,1); f = 2*tp/np.maximum(ps+ts,1)
    mi = prf(Yb, H, average="micro", zero_division=0); ma = prf(Yb, H, average="macro", zero_division=0)
    order = np.argsort(-P, 1, kind="stable")
    o = dict(HL=(H!=Yb).mean(), F1=f.mean(), P=p.mean(), R=r.mean(), microF1=mi[2], macroF1=ma[2], GTD=H[n,gt].mean(),
             GTD95=(P>=.95)[n,gt].mean(), GTD20=(P>=.2)[n,gt].mean(), top1=(order[:,0]==gt).mean(),
             top5=(order[:,:5]==gt[:,None]).any(1).mean(), DDsize=ps.mean(), DDsize20=(P>=.2).sum(1).mean(), DDsize_true=ts.mean())
    o = {k: round(float(100*v if "size" not in k else v), 2) for k, v in o.items()}
    if per_class:
        c = prf(Yb, H, average=None, zero_division=0)
        o["per_disease"] = {l: dict(P=round(100*c[0][i],2), R=round(100*c[1][i],2), F1=round(100*c[2][i],2), n_ddx=int(c[3][i]),
                            GTD=round(100*float(H[gt==i,i].mean()),2) if (gt==i).any() else None) for i,l in enumerate(labels)}
    return o
