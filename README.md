# Benchmarking transformer models for multilabel differential diagnosis

Code, data-construction recipes and results for the paper
*Benchmarking transformer models for multilabel differential diagnosis from synthetic patient reports and external clinical cases*
(Scientific Reports, under revision). Zenodo: [10.5281/zenodo.25666646](https://doi.org/10.5281/zenodo.25666646) (all versions; this repository is version 1, the per-run predictions are version 2).

The study turns DDXPlus patients into free-text reports and fine-tunes seven encoders to predict the differential
diagnosis (49 conditions) as multi-label classification. It compares them with classical baselines and an open LLM, and
tests them on reworded reports, clinician-style notes and two external sets of real text.

**This is a research benchmark on synthetic data. The models are not validated for clinical use.**

## Contents

| Path | What it is |
|---|---|
| `scripts/` | The full pipeline, from DDXPlus files to tables and figures (order below) |
| `scripts/templates.py` | The 223 sentence templates used to write reports |
| `data/processed/labels.json` | The 49 condition labels, in model output order |
| `data/processed/paraphrase_bank.json` | Paraphrases of each template sentence: training pool and held-out (test-only) pool |
| `data/processed/clinician_notes.jsonl` | 490 clinician-style notes (10 per condition) written by Gemma 4 12B from held-out test patients; `i` is the index in `test.jsonl` |
| `data/processed/SHA256SUMS` | Checksums of the rebuilt splits and test sets, to check a rebuild |
| `data/external/medcase_labels.csv` | MedCaseReasoning cases used (PMCID, published diagnosis, DDXPlus label, strict/broad tier, reason, whether the text names the diagnosis). No case text |
| `data/external/symptom2disease_labels.csv` | Symptom2Disease rows used and their DDXPlus label. No text |
| `results/analysis/` | Per-run metrics, seed summaries, bootstrap intervals, paired tests, threshold curves, per-condition results, LLM comparison |
| `results/llm/` | Raw answers of Qwen3-14B (zero-shot and 3-shot) for every case |
| `results/logs/` | Training logs of all 97 encoder runs |
| `results/codes_*`, `results/tfidf_*` | Outputs of the evidence-code and TF-IDF baselines |
| `results/audit.json` | Train/test overlap audit |

The per-run test logits of all 97 encoder runs are in a separate file on Zenodo, `ddx-benchmark-predictions.zip`
(unzip into `results/` to rerun the analysis without training).
The fine-tuned model checkpoints (seed 17, all 23 model-configuration pairs) are available from the
corresponding author on request.

## Data you need to download

1. **DDXPlus** (CC BY 4.0, Fansi Tchango et al., 2022): put `train.csv`, `validate.csv`, `test.csv`,
   `release_evidences.json` and `release_conditions.json` (English release) in `data/ddxplus/`.
2. **MedCaseReasoning** (MIT licence, Wu et al., 2025): save the core split as `data/external/medcasereasoning_core.csv`.
3. **Symptom2Disease** (Barman, 2023): save it as `data/external/symptom2disease.csv`.

## Reproducing the results

Python 3.11, `pip install -r requirements.txt`. Steps that call a local LLM need [Ollama](https://ollama.com) with
`qwen3:14b` and `gemma4:12b`. Run everything from `scripts/`.

```bash
python build_data.py          # class-balanced splits (sampling seed 117) and template reports
python make_paraphrases.py    # paraphrase bank (Qwen3-14B); the released bank is in data/processed already
python fix_bank.py            # hand-written fixes to the bank
python augment.py             # SP / MTD training configurations and the shifted test sets
python audit.py               # train/test overlap audit
python make_notes.py          # clinician-style notes (Gemma 4 12B); released in data/processed already
python external.py            # external sets from the downloaded files
python review_external.py     # strict/broad labelling of MedCase matches (written rules)
python classical.py tfidf_lr  # also: tfidf_svm, codes_lr
python boosting.py            # gradient boosting on evidence codes
python run_queue.py           # all 97 encoder runs (one GPU, resumable); or: python train.py MODEL CONFIG SEED
python analyze.py --boot 2000 # seed statistics, thresholds, bootstrap and Holm-corrected tests
python llm_baseline.py        # open-LLM baseline (Qwen3-14B), resumable
python llm_compare.py         # LLM vs encoders on the same cases
python make_tables.py; python make_figures.py; python make_supplement.py
python make_schematic.py; python make_conversion_figure.py   # Figs 1 and 2
```

The LLM-generated files (paraphrase bank, clinician-style notes, LLM answers) are released because a rerun of a
local LLM is not guaranteed to give identical text. `data/processed/SHA256SUMS` lists checksums of the splits and test sets used in the paper, so a rebuild with the
released files can be compared against them.

Models: `bert`, `distilbert`, `roberta`, `bdsbert` (Bio_Discharge_Summary_BERT), `modernbert`, `bcmodernbert`
(BioClinical ModernBERT), `deberta` (DeBERTa-v3-base). Configurations: `base`, `sp`, `mtd`, `spmtd`, `soft`.
Seeds: 17, 987, 1153 for every configuration, plus 2024 and 4242 for `base` and `spmtd`.

## Notes and limitations

- The sentence templates, term list and paraphrases of the first version of this work could not be recovered and
  were rebuilt; the rebuilt pipeline reproduces the first version's BERT results closely (held-out F1 97.40 vs 97.44).
- The MedCase strict/broad labels were assigned by an AI assistant following written rules (`review_external.py`),
  not by a clinician, unless stated otherwise in the paper.
- See the Limitations section of the paper.

## Licence and citation

Code: MIT (see `LICENSE`). Derived data follow the licences of their sources (DDXPlus: CC BY 4.0).
Please cite the paper and DDXPlus. Citation details will be added on publication.
