# Results tables (preview)

### tab:main: Results on the held-out DDXPlus test set (4,836 patients).

| Model | Setup | F1 | Hamming loss | Macro-F1 | GTD | Top-5 | DD size | Seeds |
|---|---|---|---|---|---|---|---|---|
| BERT | Base | 97.34 ± 0.10 | 0.87 ± 0.03 | 97.73 ± 0.13 | 99.88 ± 0.02 | 75.66 ± 1.34 | 9.32 ± 0.07 | 5 |
|  | +SP | 97.27 ± 0.06 | 0.88 ± 0.02 | 97.69 ± 0.09 | 99.85 ± 0.06 | 74.90 ± 1.21 | 9.34 ± 0.03 | 3 |
|  | +MTD | 97.34 ± 0.11 | 0.87 ± 0.03 | 97.68 ± 0.06 | 99.88 ± 0.07 | 75.03 ± 1.61 | 9.34 ± 0.02 | 3 |
|  | +SP+MTD | 97.24 ± 0.09 | 0.90 ± 0.02 | 97.67 ± 0.10 | 99.87 ± 0.06 | 75.24 ± 1.29 | 9.32 ± 0.03 | 5 |
|  | Soft targets | 92.91 ± 0.12 | 2.29 ± 0.05 | 94.14 ± 0.19 | 99.59 ± 0.09 | 95.46 ± 0.35 | 9.21 ± 0.07 | 3 |
| DistilBERT | Base | 97.19 ± 0.13 | 0.91 ± 0.04 | 97.62 ± 0.13 | 99.88 ± 0.07 | 77.77 ± 1.20 | 9.31 ± 0.04 | 5 |
|  | +SP | 97.01 ± 0.08 | 0.96 ± 0.01 | 97.45 ± 0.03 | 99.84 ± 0.04 | 77.31 ± 2.03 | 9.32 ± 0.02 | 3 |
|  | +MTD | 97.06 ± 0.14 | 0.96 ± 0.04 | 97.45 ± 0.11 | 99.82 ± 0.04 | 77.91 ± 1.87 | 9.25 ± 0.02 | 3 |
|  | +SP+MTD | 97.06 ± 0.05 | 0.96 ± 0.01 | 97.46 ± 0.05 | 99.89 ± 0.04 | 76.94 ± 2.19 | 9.33 ± 0.04 | 5 |
| RoBERTa | Base | 97.28 ± 0.14 | 0.88 ± 0.03 | 97.64 ± 0.08 | 99.88 ± 0.05 | 74.99 ± 1.29 | 9.34 ± 0.06 | 5 |
|  | +SP | 97.20 ± 0.13 | 0.93 ± 0.04 | 97.47 ± 0.10 | 99.76 ± 0.08 | 74.97 ± 1.08 | 9.31 ± 0.03 | 3 |
|  | +MTD | 97.23 ± 0.05 | 0.92 ± 0.02 | 97.50 ± 0.00 | 99.82 ± 0.10 | 74.92 ± 0.89 | 9.33 ± 0.05 | 3 |
|  | +SP+MTD | 97.17 ± 0.14 | 0.92 ± 0.04 | 97.48 ± 0.16 | 99.82 ± 0.07 | 74.20 ± 1.09 | 9.32 ± 0.04 | 5 |
| BioDischargeSummaryBERT | Base | 97.30 ± 0.11 | 0.88 ± 0.04 | 97.67 ± 0.11 | 99.82 ± 0.06 | 75.38 ± 0.60 | 9.31 ± 0.03 | 5 |
|  | +SP | 97.18 ± 0.04 | 0.91 ± 0.01 | 97.48 ± 0.09 | 99.85 ± 0.04 | 75.78 ± 0.96 | 9.31 ± 0.02 | 3 |
|  | +MTD | 97.22 ± 0.04 | 0.92 ± 0.03 | 97.55 ± 0.08 | 99.86 ± 0.08 | 75.24 ± 1.09 | 9.31 ± 0.02 | 3 |
|  | +SP+MTD | 97.27 ± 0.11 | 0.90 ± 0.03 | 97.60 ± 0.10 | 99.85 ± 0.06 | 75.79 ± 0.56 | 9.34 ± 0.04 | 5 |
| ModernBERT | Base | 97.38 ± 0.06 | 0.85 ± 0.03 | 97.74 ± 0.12 | 99.92 ± 0.05 | 79.18 ± 2.01 | 9.32 ± 0.04 | 5 |
|  | +SP+MTD | 97.09 ± 0.24 | 0.92 ± 0.04 | 97.62 ± 0.13 | 99.85 ± 0.12 | 80.20 ± 1.88 | 9.33 ± 0.05 | 5 |
| BioClinical ModernBERT | Base | 97.46 ± 0.15 | 0.83 ± 0.03 | 97.86 ± 0.06 | 99.94 ± 0.02 | 80.57 ± 0.63 | 9.33 ± 0.02 | 5 |
|  | +SP+MTD | 97.22 ± 0.06 | 0.89 ± 0.03 | 97.65 ± 0.05 | 99.94 ± 0.02 | 79.97 ± 2.31 | 9.36 ± 0.01 | 5 |
| DeBERTa-v3 | Base | 97.24 ± 0.12 | 0.92 ± 0.04 | 97.50 ± 0.13 | 99.85 ± 0.04 | 77.89 ± 1.55 | 9.32 ± 0.07 | 5 |
|  | +SP+MTD | 97.14 ± 0.12 | 0.92 ± 0.03 | 97.54 ± 0.06 | 99.76 ± 0.15 | 77.77 ± 1.19 | 9.30 ± 0.02 | 5 |
| LR on evidence codes | -- | 89.58 | 3.53 | 90.57 | 99.75 | 98.06 | 9.68 | 1 |
| GBM on evidence codes | -- | 97.07 | 0.92 | 97.79 | 99.96 | 95.62 | 9.31 | 1 |
| TF-IDF + LR | -- | 91.89 | 2.74 | 93.04 | 99.94 | 97.83 | 9.65 | 1 |
| TF-IDF + linear SVM | -- | 91.90 | 2.70 | 93.10 | 99.92 | 98.14 | 9.51 | 1 |

F1: sample-averaged F1 (%). Hamming loss in % of label decisions. GTD: share of patients whose reference pathology is in the predicted differential. Top-5: reference pathology among the five highest scores. DD size: mean number of pathologies predicted. Encoders: mean ± SD over seeds (3--5 per row) at the threshold chosen on the validation set. SP: sequence paraphrasing; MTD: medical term diversification; soft targets: trained on the DDXPlus differential probabilities.

### tab:shift: Sample F1 (%) when the wording of the test reports changes.

| Model | Setup | Held-out | Typos | No history | Synonyms | Paragraph | Reworded | Clinician-style notes |
|---|---|---|---|---|---|---|---|---|
| BERT | Base | 97.3 ± 0.1 | 93.5 ± 0.1 | 96.7 ± 0.1 | 94.0 ± 0.4 | 97.3 ± 0.2 | 81.8 ± 4.2 | 82.4 ± 3.3 |
|  | +SP+MTD | 97.2 ± 0.1 | 93.6 ± 0.1 | 96.6 ± 0.1 | 97.1 ± 0.1 | 97.2 ± 0.0 | 90.4 ± 1.7 | 87.2 ± 0.9 |
| DistilBERT | Base | 97.2 ± 0.1 | 92.5 ± 0.6 | 96.5 ± 0.2 | 93.7 ± 0.2 | 97.0 ± 0.1 | 80.7 ± 5.2 | 70.8 ± 9.7 |
|  | +SP+MTD | 97.1 ± 0.0 | 93.0 ± 0.3 | 96.4 ± 0.1 | 96.9 ± 0.0 | 96.9 ± 0.1 | 88.6 ± 3.1 | 79.7 ± 8.7 |
| RoBERTa | Base | 97.3 ± 0.1 | 94.6 ± 0.4 | 96.8 ± 0.1 | 94.7 ± 0.6 | 96.8 ± 0.5 | 90.4 ± 0.4 | 82.1 ± 2.4 |
|  | +SP+MTD | 97.2 ± 0.1 | 94.6 ± 0.3 | 96.6 ± 0.1 | 97.1 ± 0.1 | 96.1 ± 0.8 | 94.7 ± 0.3 | 82.5 ± 2.4 |
| BioDischargeSummaryBERT | Base | 97.3 ± 0.1 | 93.6 ± 0.3 | 96.8 ± 0.1 | 93.8 ± 0.5 | 97.3 ± 0.1 | 81.0 ± 4.0 | 78.1 ± 5.2 |
|  | +SP+MTD | 97.3 ± 0.1 | 93.8 ± 0.2 | 96.7 ± 0.1 | 97.1 ± 0.1 | 97.2 ± 0.1 | 87.8 ± 4.4 | 82.2 ± 3.5 |
| ModernBERT | Base | 97.4 ± 0.1 | 91.4 ± 0.7 | 96.7 ± 0.2 | 93.9 ± 0.3 | 96.3 ± 0.2 | 63.0 ± 3.8 | 48.7 ± 7.4 |
|  | +SP+MTD | 97.1 ± 0.2 | 92.2 ± 0.5 | 96.5 ± 0.1 | 96.8 ± 0.2 | 96.2 ± 0.4 | 80.1 ± 4.2 | 53.9 ± 7.2 |
| BioClinical ModernBERT | Base | 97.5 ± 0.1 | 92.5 ± 0.4 | 96.9 ± 0.1 | 94.4 ± 0.3 | 96.7 ± 0.2 | 72.4 ± 2.5 | 60.1 ± 5.1 |
|  | +SP+MTD | 97.2 ± 0.1 | 93.2 ± 0.5 | 96.7 ± 0.1 | 97.0 ± 0.1 | 96.6 ± 0.1 | 86.4 ± 2.7 | 67.4 ± 5.4 |
| DeBERTa-v3 | Base | 97.2 ± 0.1 | 93.9 ± 0.3 | 96.7 ± 0.1 | 94.2 ± 0.3 | 97.2 ± 0.1 | 87.1 ± 2.5 | 68.9 ± 7.7 |
|  | +SP+MTD | 97.1 ± 0.1 | 94.1 ± 0.3 | 96.6 ± 0.2 | 97.1 ± 0.1 | 97.1 ± 0.1 | 94.9 ± 1.2 | 72.8 ± 6.6 |
| TF-IDF + LR | -- | 91.9 | 85.5 | -- | 87.8 | 91.8 | 33.1 | 32.6 |
| TF-IDF + linear SVM | -- | 91.9 | 85.5 | -- | 87.7 | 91.7 | 37.0 | 34.8 |

Each column is the held-out patients' reports rewritten in one way (Table~ref{tab:testsets); Reworded and clinician-style notes are written by local language models and share no sentence templates with training. Encoders: mean ± SD over seeds, validation threshold.

### tab:external: Accuracy (%) on external case descriptions.

| Model | Setup | MedCase top-1 | MedCase top-5 | Strict top-5 | Strict, unnamed top-5 | Symptom2Disease top-1 | Symptom2Disease top-5 |
|---|---|---|---|---|---|---|---|
| BERT | Base | 12.0 ± 4.4 | 31.4 ± 2.8 | 32.4 ± 3.1 | 33.7 ± 4.1 | 7.5 ± 2.4 | 29.2 ± 6.3 |
|  | +SP+MTD | 9.4 ± 3.2 | 29.8 ± 3.1 | 30.2 ± 2.8 | 31.1 ± 3.0 | 6.0 ± 2.9 | 33.7 ± 5.5 |
| DistilBERT | Base | 5.1 ± 4.3 | 18.0 ± 7.1 | 18.5 ± 8.0 | 19.5 ± 9.5 | 7.3 ± 4.5 | 28.3 ± 3.7 |
|  | +SP+MTD | 4.0 ± 1.8 | 17.6 ± 3.5 | 18.6 ± 4.3 | 20.5 ± 4.4 | 7.6 ± 2.5 | 39.0 ± 6.5 |
| RoBERTa | Base | 5.0 ± 2.7 | 21.4 ± 3.9 | 22.1 ± 4.2 | 24.3 ± 4.5 | 8.1 ± 3.3 | 37.5 ± 8.8 |
|  | +SP+MTD | 4.3 ± 3.0 | 19.3 ± 6.3 | 19.4 ± 6.8 | 20.8 ± 7.2 | 6.0 ± 3.0 | 46.2 ± 6.1 |
| BioDischargeSummaryBERT | Base | 5.5 ± 3.9 | 26.2 ± 5.3 | 26.4 ± 6.2 | 26.3 ± 8.9 | 8.0 ± 3.1 | 33.0 ± 7.6 |
|  | +SP+MTD | 6.0 ± 4.0 | 25.6 ± 4.8 | 25.3 ± 5.5 | 25.3 ± 8.0 | 5.3 ± 4.1 | 26.1 ± 8.2 |
| ModernBERT | Base | 2.3 ± 0.9 | 14.2 ± 3.7 | 13.3 ± 3.9 | 13.1 ± 4.4 | 2.5 ± 2.2 | 35.7 ± 12.2 |
|  | +SP+MTD | 2.2 ± 1.4 | 15.5 ± 5.4 | 15.6 ± 6.3 | 16.3 ± 7.6 | 4.1 ± 2.4 | 42.4 ± 7.8 |
| BioClinical ModernBERT | Base | 2.8 ± 1.9 | 16.1 ± 5.1 | 15.8 ± 5.7 | 15.9 ± 6.4 | 4.4 ± 3.0 | 33.3 ± 8.7 |
|  | +SP+MTD | 2.9 ± 0.9 | 16.7 ± 4.1 | 15.6 ± 4.7 | 15.6 ± 4.9 | 6.3 ± 1.6 | 40.2 ± 9.7 |
| DeBERTa-v3 | Base | 8.8 ± 8.1 | 26.1 ± 6.1 | 26.7 ± 7.1 | 28.5 ± 8.2 | 2.9 ± 3.0 | 22.9 ± 4.1 |
|  | +SP+MTD | 3.8 ± 1.9 | 21.4 ± 8.5 | 22.3 ± 9.4 | 22.9 ± 9.5 | 5.0 ± 2.6 | 33.4 ± 5.0 |
| TF-IDF + LR | -- | -- | 10.5 | -- | -- | -- | 19.5 |
| TF-IDF + linear SVM | -- | -- | 9.3 | -- | -- | -- | 19.0 |

MedCase: 428 published case reports mapped to the 49 DDXPlus pathologies (strict: 363 with an exact match; unnamed: strict cases whose text does not name the diagnosis). Symptom2Disease: 200 patient-written symptom descriptions for four pathologies. Top-k: the reference pathology is among the k highest scores. Encoders: mean ± SD over seeds.

### tab:ablation: Effect of the two augmentation modules on sample F1 (%).

| Model | Setup | Held-out | Synonyms | Reworded | Notes |
|---|---|---|---|---|---|
| BERT | Base | 97.3 ± 0.1 | 94.0 ± 0.4 | 81.8 ± 4.2 | 82.4 ± 3.3 |
|  | +SP | 97.3 ± 0.1 | 94.3 ± 0.2 | 92.2 ± 1.1 † | 87.9 ± 0.0 † |
|  | +MTD | 97.3 ± 0.1 | 97.2 ± 0.1 † | 84.2 ± 2.1 | 82.9 ± 0.8 |
|  | +SP+MTD | 97.2 ± 0.1 | 97.1 ± 0.1 † | 90.4 ± 1.7 † | 87.2 ± 0.9 † |
| DistilBERT | Base | 97.2 ± 0.1 | 93.7 ± 0.2 | 80.7 ± 5.2 | 70.8 ± 9.7 |
|  | +SP | 97.0 ± 0.1 | 93.6 ± 0.1 † | 89.2 ± 2.1 † | 82.1 ± 3.9 † |
|  | +MTD | 97.1 ± 0.1 | 97.0 ± 0.2 † | 84.0 ± 1.5 | 73.6 ± 6.0 |
|  | +SP+MTD | 97.1 ± 0.0 | 96.9 ± 0.0 † | 88.6 ± 3.1 † | 79.7 ± 8.7 † |
| RoBERTa | Base | 97.3 ± 0.1 | 94.7 ± 0.6 | 90.4 ± 0.4 | 82.1 ± 2.4 |
|  | +SP | 97.2 ± 0.1 | 94.3 ± 0.3 | 94.6 ± 0.3 † | 82.1 ± 4.6 |
|  | +MTD | 97.2 ± 0.1 | 97.2 ± 0.1 † | 90.2 ± 1.4 | 82.2 ± 0.7 |
|  | +SP+MTD | 97.2 ± 0.1 | 97.1 ± 0.1 † | 94.7 ± 0.3 † | 82.5 ± 2.4 |
| BioDischargeSummaryBERT | Base | 97.3 ± 0.1 | 93.8 ± 0.5 | 81.0 ± 4.0 | 78.1 ± 5.2 |
|  | +SP | 97.2 ± 0.0 | 93.9 ± 0.3 | 87.6 ± 4.2 † | 86.8 ± 1.2 † |
|  | +MTD | 97.2 ± 0.0 | 97.2 ± 0.0 † | 81.7 ± 4.8 † | 79.1 ± 4.3 |
|  | +SP+MTD | 97.3 ± 0.1 | 97.1 ± 0.1 † | 87.8 ± 4.4 † | 82.2 ± 3.5 † |

 †: differs from the same model's Base setup after Holm correction (paired two-level bootstrap over seeds and patients, p<0.05). Mean ± SD over seeds, validation threshold.

### tab:overlap: Held-out results split by whether the patient's exact symptom set occurs in training.

| Model | Setup | Seen F1 | Unseen F1 | Seen top-5 | Unseen top-5 |
|---|---|---|---|---|---|
| BERT | Base | 99.02 ± 0.35 | 96.90 ± 0.11 | 70.4 ± 2.0 | 77.0 ± 1.5 |
| DistilBERT | Base | 99.06 ± 0.14 | 96.70 ± 0.16 | 71.5 ± 1.6 | 79.4 ± 1.2 |
| RoBERTa | Base | 99.05 ± 0.14 | 96.82 ± 0.17 | 70.3 ± 1.0 | 76.2 ± 1.5 |
| BioDischargeSummaryBERT | Base | 98.95 ± 0.34 | 96.87 ± 0.09 | 70.0 ± 1.1 | 76.8 ± 0.8 |
| ModernBERT | Base | 99.04 ± 0.13 | 96.94 ± 0.06 | 75.5 ± 2.3 | 80.1 ± 2.1 |
| BioClinical ModernBERT | Base | 99.15 ± 0.17 | 97.03 ± 0.16 | 77.8 ± 2.4 | 81.3 ± 0.4 |
| DeBERTa-v3 | Base | 98.97 ± 0.17 | 96.79 ± 0.12 | 71.7 ± 2.9 | 79.5 ± 1.6 |
| LR on evidence codes | -- | 94.44 | 88.32 | 99.6 | 97.7 |
| GBM on evidence codes | -- | 99.12 | 96.53 | 93.3 | 96.2 |
| TF-IDF + LR | -- | 96.32 | 90.74 | 98.8 | 97.6 |
| TF-IDF + linear SVM | -- | 96.40 | 90.74 | 98.3 | 98.1 |

Seen: test patients whose full set of evidences also occurs for a training patient (20.6% of the test set); unseen: all others.

### tab:llm: An open LLM without fine-tuning against fine-tuned encoders on the same cases (%).

| Model | Setup | Top-1 | Top-5 | F1 | Top-1 | Top-5 | F1 | Top-1 | Top-5 | Unnamed | Top-1 | Top-5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen3-14B | Zero-shot | 53.7 | 81.7 | 31.6 | 57.4 | 78.8 | 30.9 | 57.9 | 80.4 | 78.8 | 48.5 | 66.0 |
| Qwen3-14B | 3-shot | 65.3 | 88.7 | 36.0 | 64.1 | 85.3 | 35.1 | 60.3 | 79.2 | 76.5 | 42.0 | 68.0 |
| BERT | Base | 29.4 | 73.2 | 97.4 | 30.4 | 80.4 | 82.4 | 12.0 | 31.4 | 33.8 | 7.5 | 29.2 |
| BERT | +SP+MTD | 28.9 | 73.8 | 97.4 | 32.0 | 82.5 | 87.2 | 9.4 | 29.8 | 31.1 | 6.0 | 33.7 |
| BERT | Soft targets | 56.8 | 96.2 | 93.3 | 48.2 | 92.2 | 84.5 | 5.0 | 25.6 | 25.1 | 15.2 | 44.0 |
| RoBERTa | +SP+MTD | 30.6 | 73.5 | 97.4 | 36.5 | 81.4 | 82.5 | 4.3 | 19.2 | 20.8 | 6.0 | 46.2 |
| DeBERTa-v3 | +SP+MTD | 31.6 | 76.4 | 97.3 | 38.5 | 87.3 | 72.8 | 3.8 | 21.4 | 22.9 | 5.0 | 33.4 |

Held-out: the same random sample of 300 test patients for all rows. Notes: all 490 clinician-style notes. MedCase: 428 cases; Unnamed: top-5 on the 259 strict cases whose text does not name the diagnosis. S2D: Symptom2Disease. The LLM lists up to ten of the 49 pathologies in order; all listed pathologies count as predicted. Encoders: per-patient results averaged over seeds, validation threshold.
