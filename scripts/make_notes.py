"""Clinician-style test set: 490 held-out DDXPlus test patients (10 per disease) rewritten by a local LLM as third-person prose.
Replaces the lost 100-sample custom set. LLM-written, not doctor-validated; labels are the original DDXPlus differentials.
Written by gemma4, not by the qwen3 model used for training paraphrases. Patients whose symptom set occurs in training are skipped."""
import json, re, random, sys, time, urllib.request, collections
from common import *; from build_data import sentence, sections
OUT = DP/"clinician_notes.jsonl"; PER = 10
def pick():
    seen = {tuple(sorted(r["evidences"])) for r in load("train")}; by = collections.defaultdict(list)
    for i, r in enumerate(load("test")): by[r["pathology"]].append((tuple(sorted(r["evidences"])) in seen, i, r))
    g = random.Random(2026); out = []
    for d in LABELS:
        c = by[d]; g.shuffle(c); c.sort(key=lambda x: x[0]); out += [(i, dup, r) for dup, i, r in c[:PER]]
    return [out[j] for k in range(PER) for j in range(k, len(out), PER)]   # one per disease first, so a partial file is balanced
def ask(r, seed):
    h, s = sections(r["evidences"]); f = lambda L: "\n".join("- " + sentence(e) for e in L)
    p = f"""Rewrite this patient's self-report as a short clinical note, the way a doctor would write it in the third person.
Rules: flowing prose, no lists. Combine related facts into single sentences. Use natural clinical or everyday wording instead of copying phrases; "(R)" and "(L)" mean right and left. Merge redundant facts. State every distinct fact, keep every negation, and do not add any symptom, finding, duration, test or diagnosis that is not given. Do not suggest a diagnosis.
First paragraph: history. Second paragraph: symptoms. Output only the note.

Patient: {"male" if r["sex"]=="M" else "female"}, age {r["age"]}
History:\n{f(h)}\nSymptoms:\n{f(s)}"""
    b = json.dumps({"model":"gemma4:12b","messages":[{"role":"user","content":p}],"think":False,"stream":False,"keep_alive":"10m","options":{"temperature":0.7,"seed":seed,"num_ctx":4096,"num_predict":700}}).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", b), timeout=180))["message"]["content"].strip()
def problems(t, r):
    q = []; names = [l.split(" (")[0].split(" /")[0].lower() for l in LABELS]; src = r["text"].lower()
    if re.search(r"(?m)^\s*[-*•]|\*\*|\bI\b (?!V)", t): q.append("format")
    if any(re.search(r"\b"+re.escape(n)+r"\b", t.lower()) and n not in src for n in names if n not in ("bronchitis",)): q.append("names diagnosis")
    m = re.search(r"pain intensity is (\d+)", r["text"])
    if m and not re.search(rf"\b{m.group(1)}\b", t): q.append("pain score lost")
    if "\n" not in t: q.append("paragraphs")
    return q
if __name__ == "__main__":
    P = pick(); done = {json.loads(x)["i"] for x in open(OUT, encoding="utf8")} if OUT.exists() else set(); lim = int(sys.argv[1]) if len(sys.argv)>1 else len(P); t0 = time.time()
    print(len(P), "patients;", sum(d for _,d,_ in P), "share a symptom set with training")
    for n, (i, dup, r) in enumerate(P[:lim]):
        if i in done: continue
        for seed in range(3):
            t = ask(r, seed); q = problems(t, r)
            if not q: break
        a, _, b = t.partition("\n"); text = f"The following is a list of medical history and symptoms described by a patient.\nSex: {'Male' if r['sex']=='M' else 'Female'}, Age: {r['age']}\nMedical History:\n{a.strip()}\nSymptoms:\n{b.strip()}\n"
        open(OUT, "a", encoding="utf8").write(json.dumps(dict(i=i, dup=dup, flags=q, text=text), ensure_ascii=False)+"\n")
        if n % 20 == 0 or lim < 9: print(n, round(time.time()-t0), "s", q, flush=True)
    print("done")
