"""Paraphrase bank for Sequence Paraphrasing and the held-out-wording test.
Each template gets several paraphrases from a local model; half are for training, half only for testing."""
import json, re, sys, time, urllib.request, random
from pathlib import Path
from templates import POS, NEG
OUT = Path(__file__).resolve().parents[1]/"data"/"processed"/"paraphrase_bank.json"
MODEL = "qwen3:14b"; K = 8
SCHEMA = {"type":"object","properties":{"paraphrases":{"type":"array","items":{"type":"string"},"minItems":K,"maxItems":K}},"required":["paraphrases"]}
VALUED = {"E_55":"BODYPART","E_57":"BODYPART","E_54":"ADJECTIVE","E_59":"NUMBER","E_56":"NUMBER","E_58":"NUMBER","E_133":"BODYPART",
          "E_130":"COLOR","E_134":"NUMBER","E_132":"NUMBER","E_136":"NUMBER","E_152":"BODYPART","E_204":"PLACE"}
items = []
for k in POS:
    items.append((k+"|pos", POS[k] + (f" [{VALUED[k]}]." if k in VALUED else ""), VALUED.get(k)))
    if NEG[k]: items.append((k+"|neg", NEG[k], None))
NEGW = re.compile(r"\b(not|no|never|unable|without|cannot|can't|don't|doesn't|haven't|hasn't|isn't|aren't|nowhere|none|nothing|neither|lack\w*|absen\w*|un\w+|loss|lost)\b", re.I)
def ask(s, ph, seed):
    rule = f" Keep the token [{ph}] exactly once, unchanged, in each paraphrase." if ph else ""
    msg = (f"Write {K} different paraphrases of the sentence below as a patient might say it in the first person. Vary vocabulary and "
           f"sentence structure as much as possible. Keep the exact medical meaning, including every alternative, number, time span and negation; add nothing. State it directly: no \"not X but Y\" constructions, no added timing, frequency or severity.{rule}\n\nSentence: {s}")
    b = json.dumps({"model":MODEL,"messages":[{"role":"user","content":msg}],"think":False,"stream":False,"format":SCHEMA,"keep_alive":"10m",
                    "options":{"temperature":0.8,"seed":seed,"num_ctx":2048}}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:11434/api/chat", b, {"Content-Type":"application/json"}), timeout=120))
    return json.loads(r["message"]["content"])["paraphrases"]
NEGATION = re.compile(r"n't\b|n’t\b|\b(not|no|never|none|nothing|nor|neither|nowhere|without|unable|cannot|impossible)\b", re.I)
UNIT = re.compile(r"\b(hour|day|week|month|year)s?\b", re.I)
WHEN = re.compile(r"\b(while|now|today|yesterday|moment|lately|recently|recent|yet|always|constant\w*|sometimes|often|occasional\w*|frequent\w*|regular\w*|from time to time|at times|period|span|since|mild|severe\w*|slight\w*|intense\w*|sudden\w*|quite|very)\b", re.I)
RECENT = {"lately","recently","recent"}
def ok(p, s, ph):
    """Reject changed slots or numbers, added or dropped negation, and timing or severity that is not in the source."""
    num = lambda t: set(re.findall(r"\d+(?:\.\d+)?", t))
    if ph and p.count(f"[{ph}]") != 1: return False
    if num(s) != num(p): return False
    if bool(NEGATION.search(p)) != bool(NEGATION.search(s)): return False
    if {w.lower() for w in UNIT.findall(p)} != {w.lower() for w in UNIT.findall(s)}: return False
    a, b = ({w.lower() for w in WHEN.findall(t)} for t in (p, s))
    if b & RECENT: b |= RECENT
    return a <= b and not re.search(r"had or had|has been or has been|experienced or experienced", p)
if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bank = json.load(open(OUT, encoding="utf8")) if OUT.exists() else {}
    for k, v in list(bank.items()):      # recheck stored items; anything left short is generated again
        g = [p for p in v["train"]+v["heldout"] if ok(p, v["source"], v["slot"])]
        if len(g) < 6: bank.pop(k)
        else: h = len(g)//2; v["train"], v["heldout"] = g[:h], g[h:]
    print("kept after recheck", len(bank), flush=True)
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else len(items); t = time.time()
    for key, s, ph in items[:lim]:
        if key in bank: continue
        good = []
        for seed in (17, 18, 19, 20):
            for p in ask(s, ph, seed):
                p = " ".join(p.split())
                if p and p != s and p not in good and ok(p, s, ph): good.append(p)
            if len(good) >= 6: break
        good = good[:8]; random.Random(key).shuffle(good); h = len(good)//2
        bank[key] = {"source": s, "slot": ph, "train": good[:h], "heldout": good[h:]}
        json.dump(bank, open(OUT, "w", encoding="utf8"), ensure_ascii=False, indent=1)
        if lim < 20: print(key, bank[key])
        elif len(bank) % 10 == 0: print(len(bank), "/", len(items), round(time.time()-t), "s", flush=True)
    print("done", len(bank), "short:", [k for k,v in bank.items() if len(v["train"])+len(v["heldout"]) < 6], round(time.time()-t), "s")
