"""Recreate sampled splits (published procedure, sampling seed 117) and text reports."""
import pandas as pd, json, ast, re, random, sys, time
from pathlib import Path
from templates import POS, NEG, VALUE_FIX, alternatives
ROOT = Path(__file__).resolve().parents[1]; D = ROOT/"data"/"ddxplus"; OUT = ROOT/"data"/"processed"
EV = json.load(open(D/"release_evidences.json", encoding="utf8"))
assert set(EV) == set(POS)
VAL = {a: b["en"] for e in EV.values() for a, b in e["value_meaning"].items()}
HEAD = "The following is a list of medical history and symptoms described by a patient.\nSex: {}, Age: {}\n"

def sentence(ev, mtd=False, rng=random):
    name, _, v = ev.partition("_@_")
    if not v: return POS[name]
    if v in ("V_123", "V_11", "V_10"): return NEG[name]
    if v == "V_12": return POS[name]
    a = VAL[v] if v.startswith("V") else v
    a = rng.choice(alternatives(a)) if mtd and v.startswith("V") else VALUE_FIX.get(a, a)
    return f"{POS[name]} {a}."

def sections(evidences):
    h = [e for e in evidences if EV[e.partition("_@_")[0]]["is_antecedent"]]
    return h, [e for e in evidences if e not in set(h)]

def report(sex, age, evidences, fn=sentence):
    h, s = sections(evidences)
    t = HEAD.format("Male" if sex == "M" else "Female", age) + "Medical History:\n"
    t += "".join(f"- {fn(e)}\n" for e in h) + "Symptoms:\n" + "".join(f"- {fn(e)}\n" for e in s)
    return t

def balanced(df, n, seed=117):
    return pd.concat([g if len(g) <= n else g.sample(n, random_state=seed)
        for g in (df[df.PATHOLOGY == c] for c in df.PATHOLOGY.unique())], ignore_index=True)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True); t = time.time()
    for split, f, n in [("train","train.csv",1000),("val","validate.csv",100),("test","test.csv",100)]:
        full = pd.read_csv(D/f); s = balanced(full, n)
        if split == "train": json.dump(list(s.PATHOLOGY.unique()), open(OUT/"labels.json","w",encoding="utf8"), ensure_ascii=False)
        s["evidences"] = s.EVIDENCES.map(ast.literal_eval)
        s["ddx"] = s.DIFFERENTIAL_DIAGNOSIS.map(ast.literal_eval)
        s["text"] = [report(a, b, e) for a, b, e in zip(s.SEX, s.AGE, s.evidences)]
        s = s.rename(columns={"PATHOLOGY":"pathology","AGE":"age","SEX":"sex"})[["age","sex","pathology","evidences","ddx","text"]]
        s.to_json(OUT/f"{split}.jsonl", orient="records", lines=True, force_ascii=False)
        c = s.pathology.value_counts()
        print(split, "full", len(full), "sampled", len(s), "smallest", c.tail(3).to_dict(), round(time.time()-t), "s", flush=True)
    print(s.text[0]); print(s.ddx[0])
