"""Fine-tune one encoder: python train.py MODEL CONFIG SEED [--steps N]. Settings follow the paper:
10 epochs, batch 16, AdamW lr 2e-5 wd 0.01, constant rate, best epoch by validation loss. Batches group patients of similar length to avoid padding."""
import sys, time, json, argparse, numpy as np, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, set_seed
from common import *; from metrics import evaluate; from augment import train_texts
M = dict(bert="google-bert/bert-base-uncased", distilbert="distilbert/distilbert-base-uncased", roberta="FacebookAI/roberta-base",
  bdsbert="emilyalsentzer/Bio_Discharge_Summary_BERT", modernbert="answerdotai/ModernBERT-base",
  bcmodernbert="thomas-sounack/BioClinical-ModernBERT-base", deberta="microsoft/deberta-v3-base")
a = argparse.ArgumentParser(); a.add_argument("model"); a.add_argument("config"); a.add_argument("seed", type=int)
a.add_argument("--steps", type=int, default=0); a.add_argument("--smoke", action="store_true"); a.add_argument("--epochs", type=int, default=10); a = a.parse_args()
name = f"{a.model}_{a.config}_{a.seed}"; out = RES/"encoders"; out.mkdir(exist_ok=True, parents=True)
if (out/f"{name}.json").exists() and not a.steps: print("already done", name); sys.exit()
MICRO = {"deberta": 4, "modernbert": 2, "bcmodernbert": 2}.get(a.model, 2); EVB = 16 if a.model == "deberta" else 32
set_seed(a.seed); torch.backends.cuda.matmul.allow_tf32 = True; dev = "cuda"
tok = AutoTokenizer.from_pretrained(M[a.model]); kw = dict(attn_implementation="sdpa") if a.model != "deberta" else {}
net = AutoModelForSequenceClassification.from_pretrained(M[a.model], num_labels=len(LABELS), problem_type="multi_label_classification", dtype=torch.float32, **kw).to(dev)
tr, va, te = load("train"), load("val"), load("test")
if a.smoke: tr = tr[::48]; a.epochs = 1; name = 'smoke_' + name
Y, S, _ = targets(tr); Yv, Sv, gv = targets(va); Yt, _, gt = targets(te)
if a.config == "soft": Y, Yv_loss = S, Sv      # probability targets keep the ranking inside each differential
else: Yv_loss = Yv
enc = lambda T: tok(T, truncation=True, max_length=512, add_special_tokens=True)["input_ids"]
X = enc(train_texts(tr, a.config)); full = [len(i) for i in tok([r["text"] for r in te])["input_ids"]]
def batch(ids):
    n = min(-(-max(map(len, ids))//32)*32, max(512, max(map(len, ids))));   # few distinct lengths, less GPU memory fragmentation
    x = torch.full((len(ids), n), tok.pad_token_id); m = torch.zeros_like(x)
    for i, s in enumerate(ids): x[i,:len(s)] = torch.as_tensor(np.asarray(s, dtype=np.int64)); m[i,:len(s)] = 1
    return x.to(dev, non_blocking=True), m.to(dev, non_blocking=True)
bce = torch.nn.functional.binary_cross_entropy_with_logits
def predict(ids):
    torch.cuda.empty_cache(); net.eval(); o = np.zeros((len(ids), len(LABELS)), np.float32); order = np.argsort([-len(i) for i in ids])   # longest first, so memory is reserved once
    with torch.no_grad(), torch.autocast("cuda", torch.bfloat16):
        for k in range(0, len(ids), 16 if len(ids) < 1000 else EVB):
            j = order[k:k+(16 if len(ids) < 1000 else EVB)]; x, m = batch([ids[i] for i in j]); o[j] = net(input_ids=x, attention_mask=m).logits.float().cpu().numpy()
    torch.cuda.empty_cache()   # give evaluation memory back; Windows counts it against system memory
    return o
opt = torch.optim.AdamW(net.parameters(), lr=2e-5, weight_decay=.01, fused=True); rng = np.random.default_rng(a.seed)
X = [np.array(i, dtype=np.int32) for i in X]; LEN = np.array([len(i) for i in X]); del tr; import gc; gc.collect(); Xv = enc([r["text"] for r in va])
def warm():   # one longest-possible batch first, so later batches reuse the same GPU blocks (no weight update)
    k = 16//MICRO; x = torch.full((k, 512), 100, device=dev)
    with torch.autocast("cuda", torch.bfloat16): z = net(input_ids=x, attention_mask=torch.ones_like(x)).logits
    bce(z.float(), torch.zeros_like(z, dtype=torch.float32)).backward(); opt.zero_grad(set_to_none=True)
best, best_state, log, t0 = 9e9, None, [], time.time(); step = 0
for ep in range(a.epochs):
    net.train(); warm(); p = rng.permutation(len(X))   # length grouping inside shuffled windows of 800 patients, then shuffled batches
    w = np.concatenate([q[np.argsort(LEN[q], kind="stable")] for q in np.array_split(p, max(1, len(p)//800))])
    B = [w[k:k+16] for k in range(0, len(w), 16)]; rng.shuffle(B); tot = torch.zeros((), device=dev); nb = 0
    for j in B:
        l = 0.
        for u in np.array_split(j, MICRO):   # MICRO > 1 only saves memory; gradients still cover all 16 patients
            x, m = batch([X[i] for i in u]); y = torch.tensor(Y[u]).to(dev)
            with torch.autocast("cuda", torch.bfloat16): z = net(input_ids=x, attention_mask=m).logits
            lu = bce(z.float(), y)*len(u)/len(j); lu.backward(); l = l + lu.detach()
        opt.step(); opt.zero_grad(set_to_none=True); tot += l; nb += 1; step += 1
        if a.steps and step == 50: torch.cuda.synchronize(); t1 = time.time()
        if a.steps and step == a.steps:
            torch.cuda.synchronize(); s = (time.time()-t1)/(step-50); n = -(-len(X)//16)
            print(f"{a.model}: {1/s:.1f} steps/s, {s*n/60:.1f} min/epoch, {s*n*10/60:.0f} min/10 epochs, peak {torch.cuda.max_memory_allocated()/1e9:.1f} GB, loss {tot.item()/nb:.3f}, test inputs over 512: {sum(f>512 for f in full)}/{len(full)}, max {max(full)}"); sys.exit()
    zv = predict(Xv); vl = float(bce(torch.tensor(zv), torch.tensor(Yv_loss))); e = evaluate(1/(1+np.exp(-zv)), Yv, gv)
    log.append(dict(epoch=ep, train=round(tot.item()/nb,5), val=round(vl,5), F1=e["F1"], min=round((time.time()-t0)/60,1))); print(name, log[-1], f'GPU reserved peak {torch.cuda.max_memory_reserved()/1e9:.1f} GB', flush=True)
    if vl < best: best, best_state = vl, {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}
net.load_state_dict(best_state); P = {"val": predict(Xv)}; R = {"model": M[a.model], "log": log, "torch": torch.__version__, "test_over_512": sum(f>512 for f in full)}
for k, T in json.load(open(DP/"test_sets.json", encoding="utf8")).items():
    P[k] = predict(enc(T)); R[k] = evaluate(1/(1+np.exp(-P[k])), Yt, gt, per_class=(k=="heldout"), labels=LABELS)
N = [json.loads(x) for x in open(DP/"clinician_notes.jsonl", encoding="utf8")]; ni = np.array([q["i"] for q in N]); assert len(N) == 490
P["notes"] = predict(enc([q["text"] for q in N])); R["notes"] = evaluate(1/(1+np.exp(-P["notes"])), Yt[ni], gt[ni])
P["notes_ref"] = P["heldout"][ni]; R["notes_ref"] = evaluate(1/(1+np.exp(-P["notes_ref"])), Yt[ni], gt[ni])   # same patients, template text
PRE = "The following is a list of medical history and symptoms described by a patient.\nSymptoms:\n"   # fixed in advance
for k in ("medcase", "s2d"):          # one confirmed diagnosis only, so GTD/top-k, not differential F1
    Q = json.load(open(ROOT/"data"/"external"/f"{k}.json", encoding="utf8")); g = np.array([L2I[q["pathology"]] for q in Q])
    ml = 2048 if "modernbert" in a.model else 512
    ids = tok([PRE + q["text"] for q in Q], truncation=True, max_length=ml)["input_ids"]; P[k] = predict(ids); O = np.eye(len(LABELS))[g]
    e = evaluate(1/(1+np.exp(-P[k])), O, g); R[k] = {m: e[m] for m in ("GTD","GTD20","top1","top5","DDsize","DDsize20")}
np.savez_compressed(out/f"{name}.npz", **{k: v.astype(np.float16) for k, v in P.items()})
if a.seed == 17: net.half().save_pretrained(ROOT/"models"/name); tok.save_pretrained(ROOT/"models"/name)
json.dump(R, open(out/f"{name}.json","w",encoding="utf8"), indent=1, ensure_ascii=False); print("FINISHED", name, R["heldout"]["F1"], R["reworded"]["F1"])
