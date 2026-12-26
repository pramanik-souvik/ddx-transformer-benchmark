"""Open-LLM baseline: qwen3:14b through the local Ollama server, zero-shot and 3-shot.
The model returns a ranked differential (up to 10 of the 49 DDXPlus pathologies), scored with metrics.evaluate.
Answers are cached in results/llm/ (one line per case), so the script can be stopped and restarted.
Needs the GPU: do NOT run while training is running.
Usage: python llm_baseline.py [--limit N] [--dry]"""
import argparse, difflib, re, time, urllib.request
import numpy as np, pandas as pd
from common import DP, ROOT, RES, LABELS, L2I, json, load, targets
from metrics import evaluate

MODEL, URL = "qwen3:14b", "http://127.0.0.1:11434/api/chat"
OUT = RES / "llm"; OUT.mkdir(exist_ok=True)
PREFIX = "The following is a list of medical history and symptoms described by a patient."
SYSTEM = ("You are an experienced physician. Read the patient description and give a differential diagnosis: "
          "up to 10 pathologies, most likely first, chosen ONLY from this list and written exactly as in it:\n"
          + "\n".join(f"- {l}" for l in LABELS) +
          '\nAnswer with JSON only: {"differential": ["...", "..."]}')
SCHEMA = {"type": "object", "properties": {"differential": {"type": "array", "items": {"type": "string"}}},
          "required": ["differential"]}
LOW = {l.lower(): l for l in LABELS}


def clean(t):
    return t.replace(PREFIX, "").strip()


def to_labels(names):
    out, bad = [], 0
    for n in names:
        k = n.strip().lower()
        m = LOW.get(k) or (difflib.get_close_matches(k, LOW, n=1, cutoff=0.85) or [None])[0]
        m = LOW.get(m, m) if m else None
        if m is None: bad += 1
        elif m not in out: out.append(m)
    return out[:10], bad


def ask(messages, seed=117):
    body = json.dumps({"model": MODEL, "messages": messages, "stream": False, "think": False, "format": SCHEMA,
                       "options": {"temperature": 0, "seed": seed, "num_ctx": 8192}}).encode()
    for attempt in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(URL, body, {"Content-Type": "application/json"}), timeout=600)
            return json.loads(json.loads(r.read())["message"]["content"]).get("differential", [])
        except Exception as e:   # bad JSON or a busy server: retry, then give up on this case
            err = e; time.sleep(5)
    print("  failed:", err); return None


def shots():
    """Three training patients with different pathologies; answer = reference differential by probability."""
    tr = load("train"); rng = np.random.default_rng(117); seen, ex = set(), []
    for i in rng.permutation(len(tr)):
        r = tr[i]
        if r["pathology"] in seen: continue
        seen.add(r["pathology"]); dd = [d for d, p in sorted(r["ddx"], key=lambda x: -x[1])][:10]
        ex += [{"role": "user", "content": clean(r["text"])},
               {"role": "assistant", "content": json.dumps({"differential": dd})}]
        if len(ex) == 6: return ex


def sets(limit):
    te = load("test"); Yt, _, gt = targets(te); T = json.load(open(DP / "test_sets.json", encoding="utf8"))
    idx = np.sort(np.random.default_rng(117).choice(len(te), 300, replace=False))
    N = [json.loads(x) for x in open(DP / "clinician_notes.jsonl", encoding="utf8")]; ni = np.array([int(q["i"]) for q in N])
    S = {"heldout": ([T["heldout"][i] for i in idx], Yt[idx], gt[idx]),
         "reworded": ([T["reworded"][i] for i in idx], Yt[idx], gt[idx]),
         "notes": ([q["text"] for q in N], Yt[ni], gt[ni])}
    for k in ("medcase", "s2d"):
        E = json.load(open(ROOT / "data" / "external" / f"{k}.json", encoding="utf8"))
        g = np.array([L2I[q["pathology"]] for q in E]); Y = np.zeros((len(E), len(LABELS)), np.float32); Y[np.arange(len(E)), g] = 1
        S[k] = ([q["text"] for q in E], Y, g)
    return {k: (t[:limit], Y[:limit], g[:limit]) for k, (t, Y, g) in S.items()} if limit else S


def run(mode, name, texts):
    f = OUT / f"{mode}_{name}.jsonl"
    done = [json.loads(x) for x in open(f, encoding="utf8")] if f.exists() else []
    fs = shots() if mode == "fewshot" else []
    with open(f, "a", encoding="utf8") as w:
        for i in range(len(done), len(texts)):
            t0 = time.time(); raw = ask([{"role": "system", "content": SYSTEM}, *fs, {"role": "user", "content": clean(texts[i])}])
            rec = {"i": i, "raw": raw, "sec": round(time.time() - t0, 1)}; w.write(json.dumps(rec) + "\n"); w.flush(); done.append(rec)
            if i % 50 == 0: print(f"  {mode} {name} {i}/{len(texts)} {rec['sec']}s", flush=True)
    return done


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--limit", type=int); ap.add_argument("--dry", action="store_true"); a = ap.parse_args()
    S = sets(a.limit)
    if a.dry:
        print(SYSTEM[:400], "...\n", {k: len(v[0]) for k, v in S.items()}, "\nfew-shot turns:", len(shots())); raise SystemExit
    rows = []
    for mode in ("zeroshot", "fewshot"):
        for name, (texts, Y, g) in S.items():
            recs = run(mode, name, texts); P = np.zeros_like(Y); bad = fail = 0
            for r in recs[:len(texts)]:
                if r["raw"] is None: fail += 1; continue
                labs, b = to_labels(r["raw"]); bad += b
                for k, l in enumerate(labs): P[r["i"], L2I[l]] = 1 - k / 20   # rank -> score; all listed count as predicted
            m = evaluate(P, Y, g, thr=0.5)
            rows.append(dict(mode=mode, set=name, n=len(texts), failed=fail, invalid_names=bad, **m))
            print(mode, name, {k: m[k] for k in ("F1", "GTD", "top1", "top5", "DDsize")}, "failed", fail, "invalid", bad, flush=True)
    pd.DataFrame(rows).to_csv(RES / "analysis" / ("llm_baseline.csv" if not a.limit else "llm_baseline_test.csv"), index=False)
