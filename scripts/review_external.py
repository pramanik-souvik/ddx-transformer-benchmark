"""Label review of MedCaseReasoning matches, done by Claude (AI), NOT by a clinician. Rules are written down so they can be checked.
strict = ordinary human presentation of the DDXPlus disease; broad = same disease family, but a variant, complication or special setting."""
import json, re, csv, collections
from common import *
X = ROOT/"data"/"external"; D = json.load(open(X/"medcase.json", encoding="utf8"))
ANIMAL = re.compile(r"\b(neutered|spayed|longhair|shorthair|labrador|terrier|retriever)\b", re.I)
PERIOP = re.compile(r"\b(intubated|induction of an[a]?esthesia|under general an[a]?esthesia|an[a]?esthesia was induced|premedicat\w+|intraoperative)\b", re.I)
HAND = {"PMC11831981":"abscess-like collection near the groin, not an inguinal hernia", "PMC4842045":"transplant ureter in hernia, presents as renal obstruction", "PMC5069849":"ovary in hernia, presents as acute abdomen",
 "PMC6962652":"eye complication of influenza","PMC5343125":"brain complication of influenza","PMC2474850":"brain complication of influenza","PMC4651641":"heart complication of influenza","PMC8343961":"bronchospasm under anaesthesia",
 "PMC4765066":"negative-pressure oedema after anaesthesia","PMC3401823":"negative-pressure oedema after anaesthesia","PMC10652052":"negative-pressure oedema after anaesthesia","PMC6914944":"anaphylaxis under anaesthesia",
 "PMC9536292":"presents as arrhythmia storm in long-QT syndrome","PMC8383499":"aplastic anemia is a marrow failure syndrome","PMC9017571":"presents as splenic problem; anemia already known"}
VAR = {"Pericarditis":(r"constrictive","chronic constrictive form; DDXPlus describes acute pericarditis"), "Myocarditis":(r"eosinophilic|giant","rare histological subtype"),
 "Anemia":(r"h[a]?emolytic","hemolytic anemia, not the common form"), "Sarcoidosis":(r"cardiac","heart-only sarcoidosis"), "Tuberculosis":(r"miliary|disseminated","disseminated form"),
 "Myasthenia gravis":(r"ocular","eye-only form"), "Pancreatic neoplasm":(r"neuroendocrine","neuroendocrine tumour, different presentation")}
KEY = {"Tuberculosis":r"tubercul", "Sarcoidosis":r"sarcoid", "SLE":r"lupus|\bsle\b", "Pulmonary neoplasm":r"lung (cancer|carcinoma|adenocarcinoma)|small[- ]cell", "Pulmonary embolism":r"pulmonary (thrombo)?embol", "Myocarditis":r"myocarditis", "Myasthenia gravis":r"myasthenia",
 "Guillain-Barré syndrome":r"guillain", "Influenza":r"influenza", "Anemia":r"an[a]?emia", "Pericarditis":r"pericarditis", "Boerhaave":r"boerhaave|esophageal (rupture|perforation)", "Pancreatic neoplasm":r"pancrea\w+ (cancer|carcinoma|adenocarcinoma|neoplasm)"}
keep = []
for d in D:
    p, t = d["pathology"], d["text"]; why = None
    if ANIMAL.search(t): d.update(tier="excluded", reason="animal patient")
    else:
        if d["id"] in HAND: why = HAND[d["id"]]
        elif p in VAR and re.search(VAR[p][0], re.sub(r"(?<=[a-z])(?=[A-Z])"," ",d["original"]), re.I): why = VAR[p][1]
        d.update(tier="broad" if why else "strict", reason=why or "")
    d["names_diagnosis"] = bool(re.search(KEY.get(p, re.escape(p.split(" ")[-1])), t, re.I))
    if d["tier"] != "excluded": keep.append(d)
json.dump(keep, open(X/"medcase.json","w",encoding="utf8"), ensure_ascii=False, indent=0)
with open(X/"medcase_ai_review.csv","w",encoding="utf-8-sig",newline="") as f:
    w = csv.writer(f); w.writerow(["pmcid","published_diagnosis","DDXPlus_label","tier (AI review, not clinician)","reason","text_mentions_diagnosis","case_text"])
    w.writerows([d["id"],d["original"],d["pathology"],d["tier"],d["reason"],d["names_diagnosis"],d["text"]] for d in sorted(D, key=lambda d:(d["pathology"],d["tier"])))
print(collections.Counter(d["tier"] for d in D), "text names the diagnosis:", sum(d["names_diagnosis"] for d in keep))
S = [d for d in keep if d["tier"]=="strict"]; print("strict diseases", len({d["pathology"] for d in S}), collections.Counter(d["pathology"] for d in S).most_common())
print("excluded:", [(d["id"], d["text"][:90]) for d in D if d["tier"]=="excluded"])
