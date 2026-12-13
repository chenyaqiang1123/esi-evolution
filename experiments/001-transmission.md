# EXP-001 — Cumulative transmission (proposal)

Status: not implemented; no results.

Question: does a bounded learner retain independently verified knowledge after a simulated participant replacement?

Use a small offline rule-discovery toy world with finite symbols, a fixed action set and hidden task rules. Keep the environment and inference budget fixed. Compare no inherited notes, a fixed-size curated notes condition, and a frozen rules baseline. All notes are data only; no executable artifacts, real resource control or network. A replacement is a reset of learner state; the supervisor controls all resets and supplied data.

Primary outcome: post-reset held-out task success minus the no-notes control. Secondary: anchor retention and incremental improvement over three periods; number of notes, costs and false claims. Predeclare 30 seeds as an initial pilot design, then calibrate statistical power. Report paired differences and confidence intervals. Treat leaks, budget differences and changes in hidden rules as threats to validity. The null result is publishable. Independent evaluator enforces a hard stop. Do not claim this experiment alone tests civilization.

## Exploratory first data result (2026-12-13)

The original rule-discovery experiment is still unimplemented. A narrower real-data note-transfer experiment has been executed with [source](exp001_notes.py) and [16 condition summaries](exp001_notes_summary.csv). Data: sklearn load_digits (1,797 measured handwritten digit images; https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html). Data SHA-256 over little-endian float64 features followed by int64 labels: f6d9e39f37dc45d327f6db33428ee58970ccceabb2535a5c179de35886b70443. Actual environment Python 3.13.5, NumPy 2.3.5, sklearn 1.8.0. Run python experiments/exp001_notes.py to regenerate all 480 paired rows and summaries.

30 fixed stratified splits: 800 predecessor records, 40 new records, 957 held-out records. Fixed nearest-centroid estimator, 8/16/32/64 predetermined features, 99/187/363/715 serialized bytes of class counts and quantized class centroids. Compare fresh estimator, notes, label-permuted notes, raw exemplars within the same byte ceiling, and centralized raw-data fit. Label swaps in 0/2/4/10 historical classes are induced mismatch, not observed chronological drift. At 363 bytes, intact notes 82.12%, fresh estimator 72.28%, raw exemplars 74.27%, centralized 82.12%; two swapped classes give 64.90% with notes and 72.88% with exemplars. Overlapping splits are descriptive, not independent replications. The selected sufficient statistic and its fixed weighting explain the effect; equal storage bytes do not imply equal predecessor compute. No autonomous discovery, repeated generation, physical energy measurement or original law is shown. This is exploratory (not preregistered or independently replicated), and the underlying model is standard. Raw data are not republished.

## Follow-up: precision and fixed historical-weight ablation (2026-12-13)

Executed [exp001_note_precision.py](exp001_note_precision.py) on the same dataset and same 30 splits (Python 3.13.5, NumPy 2.3.5, sklearn 1.8.0). The previous 480 rows were also rerun locally and the entire JSON output matched the saved result. The new 80 conditions (2,400 paired rows including repeated zero-weight controls) isolate quantization precision at fixed 64 features. Both notes contain ten class vectors with identical bit packing, fixed class ordering and eleven-byte headers. Predecessor class means summarize 80 records/class; the comparator retains one predetermined exemplar/class. Same storage and mixing weights do not mean same construction computation. The counts are recorded in the header but deliberately not used as the mixing weight in this ablation.

Selected mean accuracies (%), rounded to three decimals, with no induced mismatch and fixed weight 80/84:

| bits per feature | bytes | class prototype | single quantized exemplar |
|---:|---:|---:|---:|
| 1 | 91 | 83.299 | 61.731 |
| 2 | 171 | 88.875 | 65.873 |
| 4 | 331 | 89.572 | 66.858 |
| 8 | 651 | 89.617 | 66.736 |

At 8 bits, the no-history accuracy was 82.295%. Mean prototype accuracy (%) at fixed weights:

| induced swapped classes | 0 | 0.2 | 0.5 | 0.8 | 80/84 |
|---:|---:|---:|---:|---:|---:|
| 0 | 82.295 | 85.155 | 88.220 | 89.544 | 89.617 |
| 2 | 82.295 | 83.918 | 78.203 | 71.494 | 71.916 |
| 4 | 82.295 | 83.058 | 69.767 | 54.239 | 54.500 |
| 10 | 82.295 | 81.097 | 42.995 | 1.198 | 1.007 |

Run python experiments/exp001_note_precision.py to reproduce complete numerical outputs. The old 715-byte format used explicit feature indices and 0.1 intensity units; the new fixed dimension format uses 651 bytes at 8 bits, uniform [0,16] quantization and externally known schema. This is an ablation, not evidence of an optimal policy. Labels are deliberately swapped; no observed real temporal drift. No weights were selected on test outcomes. Overlapping splits, a fixed nearest-centroid decoder, a weak single-exemplar baseline, no measured energy and no independent dataset limit interpretation. Existing statistical methods explain the result; no claim of model-independent knowledge, autonomous innovation or an original law.
