"""External zero-shot sets. MedCaseReasoning labels are PROVISIONAL string matches until a doctor confirms them."""
import csv, json, re, collections
from common import *
csv.field_size_limit(10**9); X = ROOT/"data"/"external"
R = {  # DDXPlus label -> pattern that must match the WHOLE diagnosis after normalising
 "Pulmonary embolism": r"(acute |massive |bilateral |submassive |saddle )*pulmonary (thrombo)?embol(ism|us)( \(pe\))?", "Spontaneous pneumothorax": r"(primary |secondary |tension |bilateral )*spontaneous (tension )?pneumothorax",
 "Possible NSTEMI / STEMI": r"(acute )?(anterior |inferior |posterior |lateral )*(st[- ]elevation |non[- ]st[- ]elevation )?(acute )?myocardial infarction.*|n?stemi", "Pericarditis": r"(acute |recurrent |constrictive |idiopathic |effusive[- ]constrictive )*pericarditis",
 "Guillain-Barré syndrome": r"guillain[-– ]barr[eé] syndrome.*", "Atrial fibrillation": r"atrial fibrillation.*", "Acute dystonic reactions": r"(acute )?dystonic reactions?|acute dystonia.*", "Myasthenia gravis": r".*myasthenia gravis.*",
 "Anemia": r"(severe )?(iron[- ]deficiency |pernicious |megaloblastic |hemolytic |autoimmune hemolytic |warm autoimmune hemolytic |aplastic )*an[a]?emia", "Myocarditis": r"(acute |fulminant |viral |giant[- ]cell |eosinophilic |lymphocytic )*myocarditis",
 "Bronchiectasis": r"bronchiectasis", "Cluster headache": r"(chronic |episodic )?cluster headache", "Epiglottitis": r"(acute )?epiglottitis", "HIV (initial infection)": r"(acute|primary) hiv.*", "Influenza": r"influenza.*",
 "Inguinal hernia": r".*inguinal hernia.*", "Pancreatic neoplasm": r"pancreatic (ductal )?(adeno)?(carcinoma|cancer|neuroendocrine tumou?r|adenocarcinoma)", "Whooping cough": r"pertussis|whooping cough", "Pneumonia": r"(community[- ]acquired |bacterial |lobar |pneumococcal |mycoplasma |legionella |necrotizing )*pneumonia",
 "Pulmonary neoplasm": r".*(lung (cancer|adenocarcinoma|carcinoma)|small[- ]cell lung).*", "Acute rhinosinusitis": r"acute (bacterial )?(rhino)?sinusitis", "Chronic rhinosinusitis": r"chronic (rhino)?sinusitis.*", "Sarcoidosis": r"(systemic |pulmonary |cardiac )*sarcoidosis",
 "SLE": r"systemic lupus erythematosus|sle", "Tuberculosis": r"(pulmonary |miliary |disseminated )*tuberculosis", "Boerhaave": r"boerhaave.*|spontaneous (o)?esophageal (rupture|perforation)", "Bronchospasm / acute asthma exacerbation": r"(acute |severe )*(asthma|bronchospasm)( exacerbation)?",
 "Anaphylaxis": r"(.* )?anaphylaxis|anaphylactic shock", "Acute otitis media": r"acute otitis media", "Acute pulmonary edema": r"(acute |flash |cardiogenic |negative[- ]pressure )*pulmonary (o)?edema", "Bronchiolitis": r"(acute |viral )?bronchiolitis", "Unstable angina": r"unstable angina",
 "PSVT": r"(paroxysmal )?supraventricular tachycardia", "Chagas": r"chagas.*", "Bronchitis": r"(acute )?bronchitis", "GERD": r"gerd|gastroesophageal reflux disease"}
assert all(k in L2I for k in R), [k for k in R if k not in L2I]
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"(?<=[a-z])(?=[A-Z][a-z])", " ", s).replace("_"," ").lower()).strip(" .")
out, rev = [], []
for r in csv.DictReader(open(X/"medcasereasoning_core.csv", encoding="utf8")):
    d = norm(r["final_diagnosis"]); hit = [k for k,p in R.items() if re.fullmatch(p, d)]
    if hit: out.append(dict(id=r["pmcid"], text=r["case_prompt"], pathology=hit[0], original=r["final_diagnosis"])); rev.append([r["pmcid"], r["final_diagnosis"], hit[0], "", r["article_link"], r["case_prompt"]])
json.dump(out, open(X/"medcase.json","w",encoding="utf8"), ensure_ascii=False, indent=0)
with open(X/"medcase_for_doctor_review.csv","w",encoding="utf-8-sig",newline="") as f:
    w = csv.writer(f); w.writerow(["pmcid","published_diagnosis","proposed_DDXPlus_label","doctor_agrees_Y_N","link","case_text"]); w.writerows(sorted(rev, key=lambda x: x[2]))
M = {"Bronchial Asthma":"Bronchospasm / acute asthma exacerbation","Pneumonia":"Pneumonia","gastroesophageal reflux disease":"GERD","Common Cold":"URTI"}
s = [dict(id=r[""], text=r["text"], pathology=M[r["label"]], original=r["label"]) for r in csv.DictReader(open(X/"symptom2disease.csv", encoding="utf8")) if r["label"] in M]
json.dump(s, open(X/"s2d.json","w",encoding="utf8"), ensure_ascii=False, indent=0)
c = collections.Counter(o["pathology"] for o in out); L = sorted(len(o["text"].split()) for o in out)
print(len(out), "cases,", len(c), "diseases", dict(c.most_common())); print("median words", L[len(L)//2], "| s2d", len(s), "unique", len({x['text'] for x in s}))
for k in c: print(k, "<-", collections.Counter(norm(o["original"]) for o in out if o["pathology"]==k).most_common(4))
