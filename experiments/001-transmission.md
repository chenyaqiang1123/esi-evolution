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

## Follow-up: static cross-estimator record portability (2026-12-13)

Executed [source](exp001_portability.py) and archived [12 summary rows](exp001_portability_summary.csv). Two different built-in measured datasets: sklearn Wine (178, 13 features, 3 classes) and WDBC (569, 30 features, 2 classes). Source documentation: https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_wine.html and https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_breast_cancer.html . WDBC is used solely as a statistical benchmark, not a medical validation. Python 3.13.5, NumPy 2.3.5, sklearn 1.8.0. Dataset checksums and all 360 paired rows emitted by running python experiments/exp001_portability.py --output exp001_portability_results.json.

For each of 30 fixed stratified splits per dataset, historical and current records are disjoint from each other and the held-out test set. Wine: 90 historical, 15 current, 73 test; WDBC: 240 historical, 20 current, 309 test. Source uses fixed classwise KMeans (one or four centers per class) on historical records, with standardization from those records only. Serialize centers in original feature units as one label byte plus little-endian float32 coordinates per row; compare first shuffled historical exemplars at the exact same byte count. Shared feature schema and class semantics are externally supplied and not charged as payload. Fresh logistic regression, Gaussian naive Bayes, and depth-4 decision tree use current-only scaling and equal-weight supplemental rows; compare current-only, prototype, exemplar and all historical records. The full-history reference has greater data access and unmatched costs. No model checkpoints or executable notes are transferred. No energy measurement or compute matching; source clustering costs are not measured.

Primary outcome is balanced accuracy (mean per-class recall). At four centers/class, Wine prototype gains over current-only were +2.462, +5.937, +1.611 percentage points for logistic, Gaussian NB and tree respectively (636 bytes); WDBC gains +1.700, +2.281, +0.406 points (968 bytes). WDBC decision tree with one center/class was -0.137 points vs current-only, and with four centers/class was -0.613 points vs equal-byte exemplars. WDBC Gaussian NB with four centers scored 93.768%, above full-history reference 92.581%; this is model/data weighting dependent, not proof of information creation or resource superiority. At four centers, positive mean gains in all six model/dataset combinations, prototype beats equal-byte exemplar on five of six. Individual splits need not improve. All comparisons descriptive, overlapping splits and two small datasets; no independent replication, no unknown drift, no cross-task or cross-feature-semantics transfer, no universal guarantee. Static class summaries can be consumed by distinct estimator families with different outcomes; this is conventional data condensation and shared-schema data portability, not proof of model-independent knowledge or autonomous learning. Compare stronger sample selection and dataset distillation literature before claiming novelty.

## Follow-up: fixed-fragment semantic interoperability (2026-12-13)

Executed [Python source](exp001_semantics.py), [summary](exp001_semantics_summary.csv). W3C RDF 1.1 approved entailment tests were inspected via the official [manifest and descriptions](https://w3c.github.io/rdf-tests/rdf/rdf11/rdf-mt/) and repository files. The six manually normalized cases are attributed to W3C, distributed under W3C Test Suite or W3C 3-clause BSD licenses. No raw source files are redistributed; within each fixture, URI names are manually abbreviated one-to-one, with the standard vocabulary meaning fixed externally. Original input and conclusion blob SHAs, in order:

| case | premise blob | conclusion blob |
|---|---|---|
| subproperty-domain-range | c4d02aa2d741bbb3fb8e71062dbecfa56fbdc875 | e8d01fd382b139d6b2bd73ad72180702ac34baf6 |
| range-intensional | 9e4b4e272f8d6732145a31327399b25b7baf1fe4 | 92c6d1d2ecdd925e814d955327c7a9a68717ce8c |
| domain-intensional | db72370ad9f57e50aab6fae8d86a1c64b5672743 | c9da2aa083847ab9ed4c9beb91df45336394dac5 |
| subclass-cycle | 6e3f16034961e85df3886bffaf257f3cb03fee56 | 945110df19bca7415d0884ba8ae643288a1e3e21 |
| subproperty-cycle | 7fd5206f3e21d54c70d28d830edd03788dc40903 | 38406eee17453800bb49eb4d8702b55866cae8a2 |
| subclass-intensional | 12d5924cc2070134aa50d7b59216f1f74b39cafc | baafa8088209764a9f7eae398ee942fac7775fe7 |

Finite selected inference fragment (class/property transitivity, property/type propagation, domain/range). Two separately coded fixed implementations (Python set closure, SQLite relational joins) match complete closure in all 24 comparisons. Both match six of six external graph-level entailment labels with intact premises and the declared fragment, three of six when schema assertions are removed, five of six when domain/range predicates are swapped in input, four of six when both implementations add the deliberately invalid-for-RDFS schema propagation rule from a class to its superclass. In the latter condition both systems incorrectly infer the whole conclusion in the domain and range intensionality negative cases. Agreement is not independent correctness. Non-entailment is not assertion of falsity.

Byte counts 52–178 are actual serialized local-symbol dictionary plus integer premise triples, excluding the externally known abbreviation mapping, inference semantics and query; no fair comparison of full representation budgets or energy. Two cycle fixtures are trivial premise/conclusion identity checks; three of six labels are negative. Conditions are artificial perturbations and selected cases are not representative or a full RDFS compliance test. This is a fixed software conformance exercise, not a real-world learning or civilization experiment, and no original logical result is claimed. The source cases were inspected independently of the algorithms, but fixture transcription and both implementations were produced by the same authoring process. Re-run with python experiments/exp001_semantics.py for all 24 paired rows. No executable notes, adaptive system or self-modification.
