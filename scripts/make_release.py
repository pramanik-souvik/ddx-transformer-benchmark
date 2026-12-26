"""Builds the public code-and-data package in revision/release/ (local only; uploading is a separate, manual step).
  release/ddx-benchmark/            -> GitHub repository and Zenodo record (small: code, our data, analysis results)
  release/ddx-benchmark-predictions.zip -> extra Zenodo file: per-run test logits of all 97 encoder runs
Not included: DDXPlus itself (download from its source), external case texts (identifiers and labels only),
model checkpoints, doctor-review sheets and manuscript files. Usage: python make_release.py"""
import csv, hashlib, json, shutil, zipfile
from pathlib import Path

REV = Path(__file__).resolve().parents[1]
OUT = REV / "release"; PKG = OUT / "ddx-benchmark"
if PKG.exists():   # clear the old build but keep the git repository (published at github.com/pramanik-souvik/ddx-transformer-benchmark)
    for f in PKG.iterdir():
        if f.name not in (".git", ".gitignore"): shutil.rmtree(f) if f.is_dir() else f.unlink()
for d in ("scripts", "data/processed", "data/external", "results/analysis", "results/llm", "results/logs"):
    (PKG / d).mkdir(parents=True)

SCRIPTS = ["common.py", "metrics.py", "templates.py", "build_data.py", "make_paraphrases.py", "fix_bank.py", "augment.py",
           "audit.py", "make_notes.py", "external.py", "review_external.py", "train.py", "run_queue.py", "classical.py",
           "boosting.py", "analyze.py", "llm_baseline.py", "llm_compare.py", "make_tables.py", "make_figures.py",
           "make_supplement.py", "make_schematic.py", "make_schematic_detailed.py", "make_conversion_figure.py", "make_release.py"]
for s in SCRIPTS: shutil.copy(REV / "scripts" / s, PKG / "scripts" / s)

# our own data: labels, paraphrase bank, clinician-style notes (derived from DDXPlus, CC BY 4.0)
for f in ("labels.json", "paraphrase_bank.json", "clinician_notes.jsonl"):
    shutil.copy(REV / "data" / "processed" / f, PKG / "data" / "processed" / f)

# checksums of the rebuilt splits and test sets, to verify a rebuild from the official DDXPlus files
with open(PKG / "data" / "processed" / "SHA256SUMS", "w", encoding="utf8", newline="\n") as w:
    for f in ("train.jsonl", "val.jsonl", "test.jsonl", "test_sets.json"):
        w.write(f"{hashlib.sha256((REV / 'data' / 'processed' / f).read_bytes()).hexdigest()}  {f}\n")

# external sets: identifiers and labels only, no case text
MC = json.load(open(REV / "data" / "external" / "medcase.json", encoding="utf8"))
with open(PKG / "data" / "external" / "medcase_labels.csv", "w", newline="", encoding="utf8") as w:
    c = csv.writer(w); c.writerow(["pmcid", "published_diagnosis", "ddxplus_label", "tier", "reason", "text_names_diagnosis"])
    for q in MC: c.writerow([q["id"], q["original"], q["pathology"], q["tier"], q["reason"], q["names_diagnosis"]])
S2 = json.load(open(REV / "data" / "external" / "s2d.json", encoding="utf8"))
with open(PKG / "data" / "external" / "symptom2disease_labels.csv", "w", newline="", encoding="utf8") as w:
    c = csv.writer(w); c.writerow(["row_id", "original_label", "ddxplus_label"])
    for q in S2: c.writerow([q["id"], q["original"], q["pathology"]])

# results: analysis tables, LLM answers, run logs, classical-baseline outputs
for f in (REV / "results" / "analysis").glob("*"):
    if f.suffix in (".csv", ".json", ".md", ".txt", ".log"): shutil.copy(f, PKG / "results" / "analysis" / f.name)
for f in (REV / "results" / "llm").glob("*.jsonl"): shutil.copy(f, PKG / "results" / "llm" / f.name)
shutil.copy(REV / "results" / "llm" / "run.log", PKG / "results" / "llm" / "run.log")
for f in (REV / "results" / "logs").glob("*.log"): shutil.copy(f, PKG / "results" / "logs" / f.name)
for f in (REV / "results").glob("*"):
    if f.is_file() and f.stem.startswith(("codes_", "tfidf_")): shutil.copy(f, PKG / "results" / f.name)
shutil.copy(REV / "results" / "audit.json", PKG / "results" / "audit.json")
for f in ("README.md", "LICENSE", "requirements.txt"):
    if (REV / "release_files" / f).exists(): shutil.copy(REV / "release_files" / f, PKG / f)

# per-run encoder logits (Zenodo only; too large for a git repository)
Z = OUT / "ddx-benchmark-predictions.zip"
with zipfile.ZipFile(Z, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted((REV / "results" / "encoders").glob("*")):
        z.write(f, f"encoders/{f.name}")

size = sum(f.stat().st_size for f in PKG.rglob("*") if f.is_file())
print(f"package: {PKG} ({sum(1 for f in PKG.rglob('*') if f.is_file())} files, {size / 1e6:.1f} MB)")
print(f"predictions: {Z} ({Z.stat().st_size / 1e6:.1f} MB)")
