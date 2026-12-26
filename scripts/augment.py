"""Training configurations and behavioural test sets. Augmentation seed 117; no test wording is seen in training."""
import json, random, sys
from pathlib import Path
from sklearn.model_selection import train_test_split
from common import *; from build_data import sentence, report, sections, EV, VAL, HEAD
from templates import VALUE_FIX, alternatives
SRC = next(ROOT.parent.glob("Automatic-*/Automatic-*/Data Processing Scripts")); sys.path.append(str(SRC))
BANK = json.load(open(DP/"paraphrase_bank.json", encoding="utf8")) if (DP/"paraphrase_bank.json").exists() else {}

def para(ev, rng, pool):
    name, _, v = ev.partition("_@_")
    if v in ("V_123","V_11","V_10") or not v or v == "V_12":
        b = BANK[name + ("|neg" if v in ("V_123","V_11","V_10") else "|pos")]; return rng.choice(b[pool]) if b[pool] else sentence(ev)
    b = BANK[name+"|pos"]
    if not b[pool]: return sentence(ev)
    a = VAL[v] if v.startswith("V") else v
    return rng.choice(b[pool]).replace(f"[{b['slot']}]", VALUE_FIX.get(a, a))

def sp(r, rng, frac=.4, pool="train"):
    n = len(r["evidences"]); pick = set(rng.sample(range(n), int(frac*n))); ix = {id(e):i for i,e in enumerate(r["evidences"])}
    chosen = {r["evidences"][i] for i in pick}
    return report(r["sex"], r["age"], r["evidences"], lambda e: para(e, rng, pool) if e in chosen else sentence(e))
def mtd(r, rng): return report(r["sex"], r["age"], r["evidences"], lambda e: sentence(e, True, rng))

def train_texts(rows, config):
    """30% of patients are modified in every augmented configuration, so configurations differ only in the kind of change."""
    T = [r["text"] for r in rows]
    if config in ("base","soft"): return T
    _, mod = train_test_split(list(range(len(rows))), random_state=117, test_size=.3)
    a, b = train_test_split(mod, random_state=117, test_size=.5); rng = random.Random(117)
    use = {"sp": (mod, []), "mtd": ([], mod), "spmtd": (a, b)}[config]
    for i in use[0]: T[i] = sp(rows[i], rng)
    for i in use[1]: T[i] = mtd(rows[i], rng)
    return T

def typo(text, rng):
    import math, utils_for_typo as U; from string import punctuation, digits; from nltk.tokenize import word_tokenize
    U.random = rng; L = text.split("\n"); ix = [i for i,s in enumerate(L) if s.startswith("- ")]; bad = set(punctuation)|set(digits)
    for i in rng.sample(ix, int(.5*len(ix))):
        W = word_tokenize(L[i], preserve_line=True); ok = [k for k,w in enumerate(W) if len(w) > 1 and not set(w)&bad]
        for k in rng.sample(ok, math.ceil(.15*len(ok))):
            W[k] = rng.choice([U.replace_with_adjacent_char,U.add_extra_adjacent_char,U.swap_consecutive_chars,U.skip_char,U.repeat_char])(W[k])
        L[i] = " ".join(W[:-1]) + W[-1]
    return "\n".join(L)
def nohist(text, rng):
    a, b = text.split("\nSymptoms:\n"); L = a.split("\n"); ix = [i for i,s in enumerate(L) if s.startswith("- ")]
    cut = set(rng.sample(ix, int(rng.choice([.5,.6,.7,.8,.9,1.])*len(ix))))
    return "\n".join(s for i,s in enumerate(L) if i not in cut) + "\nSymptoms:\n" + b
def paragraph(t):
    out = []
    for s in t.strip().split("\n"):
        if s.startswith("- ") and out and out[-1][0]: out[-1][1] += " " + s[2:]
        elif s.startswith("- "): out.append([True, s[2:]])
        else: out.append([False, s])
    return "\n".join(x[1] for x in out) + "\n"
def test_sets(rows):
    R = lambda: random.Random(117); T = [r["text"] for r in rows]; o = {"heldout": T}
    g = R(); o["typo"] = [typo(t, g) for t in T]
    g = R(); o["nohist"] = [nohist(t, g) for t in T]
    g = R(); o["terms"] = [mtd(r, g) for r in rows]
    o["paragraph"] = [paragraph(t) for t in T]
    g = R(); o["reworded"] = [sp(r, g, 1.0, "heldout") for r in rows]
    o["reworded_paragraph"] = [paragraph(t) for t in o["reworded"]]
    return o
if __name__ == "__main__":
    rows = load("test"); S = test_sets(rows)
    json.dump(S, open(DP/"test_sets.json","w",encoding="utf8"), ensure_ascii=False)
    for k, v in S.items(): print("=====", k, sum(a!=b for a,b in zip(v, S["heldout"]))); print(v[1][:900])
