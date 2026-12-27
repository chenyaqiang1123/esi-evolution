# ESI × CST continuity: baseline calibration (Issue #32)

Prior-art 声明边界、唯一可证伪主假设与停止条件见 [Issue #32 先行研究矩阵与预注册](issue32-prior-art-and-preregistration.md)。

Status: planned calibration, no new ESI law or model experiment. This is the
single active empirical line after PR #31. The following is a research
design and engineering gate, not a claim of academic novelty.

## Prior-art overlap (2026-12-20)

| Work | Overlap and consequence |
|---|---|
| Equitz & Cover, [Successive Refinement of Information](https://isl.stanford.edu/~cover/papers/paper94.pdf) (1991); Tishby et al., [Information Bottleneck](https://arxiv.org/abs/physics/0004057) | Multigranular compression and task-relevant rate–distortion tradeoffs are established fields. ESI must not rename them as a new law. |
| Wu et al., [LongMemEval](https://arxiv.org/abs/2410.10813) (ICLR 2025); [reference code](https://github.com/xiaowu0162/LongMemEval) | Existing benchmark already distinguishes updates, temporal reasoning, multi-session reasoning, turn/session retrieval, dense retrieval, expansion and time-aware pruning. Same-byte *persistent storage* plus fresh readers is the narrower calibration boundary; not a new memory benchmark. |
| Chang et al., [MemCollab](https://arxiv.org/abs/2603.23234) (2026 preprint) | Explicitly studies cross-agent memory distortion and cross-model reuse; broadly invalidates a novelty claim based merely on transferring notes across models. |
| Wu et al., [LongMemEval-V2](https://arxiv.org/abs/2605.12493) (2026 preprint), [data schema](https://huggingface.co/datasets/xiaowu0162/longmemeval-v2/blob/main/SCHEMA.md) | 451 manually curated questions over agent trajectories, five memory abilities and accuracy/latency comparisons. Strong future downstream benchmark, but published trajectory schema does not identify gold evidence turns; answer evaluator can require a model. |
| Wang et al., [Beyond Source Records](https://arxiv.org/abs/2612.06827) (December 2026 preprint) | Source deletion/invalidation/supersession/isolation, derived-object consistency and cross-model comparisons overlap with state validity and drift. Do not claim these as novel generically. |

The differentiating *question*, not established novelty, is whether externally
verified evidence and task utility survive replacement of a reader at a
measured persistent artifact byte cap, and how the boundary changes under
knowledge updates versus stable information extraction. CST contributes a
separation of durable representation, interpretation and task state; CIL is
a possible subsequent consumer, not another experiment. Research on
state equivalence and index compression must be further reviewed before
designing any new encoder.

## Calibration (before comparing a new semantic representation)

Use the existing 2025 cleaned LongMemEval-S public data, not a new generated
world. Its histories mix compiled/simulated sessions and filler dialogue; this
is an independently released benchmark, not observations of real users.
The official README documents both evidence session IDs and evidence-turn
flags. Deterministic retrieval of those marked turns is a narrow proxy, not
question-answer success, semantic equivalence, autonomous learning or energy.

- Source: [pinned dataset](https://huggingface.co/datasets/xiaowu0162/longmemeval-cleaned/resolve/98d7416c24c778c2fee6e6f3006e7a073259d48f/longmemeval_s_cleaned.json).
  The source resolve response advertised 277,383,467 bytes and linked ETag
  d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442;
  require the SHA-256 of the complete file to match. Do not republish dialogues.
- Select the first 80 IDs under a deterministic SHA-256 sort before examining
  outcomes; exclude abstention IDs (no recovery location), reporting counts.
  Reserve other 420 IDs from calibration. Official test records remain public,
  not newly blinded; do not call this a confirmatory or contamination-free test.
- Fixed storage ceilings: 8/32/128 KiB, compressed serialized UTF-8 JSON
  including date, role, ordinal IDs and complete content. Each selected whole
  turn survives unchanged; no external reference, answer or source ID is
  stored. Per-query delivery has a separate 8 KiB uncompressed JSON ceiling.
  Bytes do not include decoder code, Python working memory or indexes; report
  encoding and reconstruction/retrieval wall time separately, no joule claim.
- Baselines: empty reset, full compressed history (unmatched storage reference),
  recency, IDF salience, and session-interleaved salience coverage. All selection
  policies are question-independent. Baseline packing uses a fitting sorted
  prefix; compression size is not strictly monotonic, so it is not an optimal
  knapsack solution. Full history gets identical delivery ceiling.
- Each archived representation is decoded independently by BM25 and TF-IDF
  cosine readers. These are classical lexical algorithms, not LLMs or
  independently installed processes. Reader indexes derive solely from
  restored records, not the source dialogue. Nothing executes record content.
- Record per-instance storage, delivered bytes, source/retained turn count,
  stored and delivered reference-turn recall, delivered reference-session
  recall, and wall times. Missing gold scores remain null. Session recall is
  weaker than turn recall; neither establishes answer correctness.
- Knowledge-update and temporal-reasoning tags enable descriptive strata;
  do not interpret category differences as controlled temporal drift.
- Before the reserved evaluation, select a typed candidate and compare with
  the strongest conventional baselines including dense retrieval and official
  key-expansion/temporal methods where feasible. Fit only on calibration IDs.
  Predeclare effect-size criterion, paired aggregation, uncertainty and
  failures; do not choose a winner after held-out inspection.
- Three plausible findings: typed candidate improves retention at equal
  storage and delivery, strong conventional methods dominate, or the
  difference is inconclusive. A failed calibration or negative result must
  be preserved.

Run locally (Python 3.12, standard library):
```sh
python -m unittest discover -s tests -p test_lme_baseline.py -v
python experiments/continuity/lme_baseline.py /path/to/longmemeval_s_cleaned.json --output calibration.json
```

The on-demand and path-triggered CI workflow downloads the pinned file and
checks its digest. Its derived calibration JSON contains no dialogue text.
Preserve the results and manifest once an actual full run is available.
Local partial-data smoke checks are not scientific results. No new candidate,
controlled drift, real model measurements or paper claims are introduced.

**Acquisition and first run:** [CI 50628808318](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50628808318) obtained the full file and verified its SHA-256, then stopped on a duplicated session ID after 7 eligible records. No calibration result was produced. Retain all occurrences as distinct ordinal storage records; score session recall against the distinct original gold IDs via evaluator-only mapping. Count repeated session occurrences and preserve turn-label recall at occurrence level. This fixes the data contract rather than excluding the record.

## First completed calibration and next baseline (2026-12-20)

[Run 50629032303](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50629032303) succeeded at head `dc7874b4732d68f615238945caa30af2439082ff` (Python 3.12). The pinned 277,383,467-byte source matched SHA-256. Of 80 preselected question IDs, 76 are non-abstention; 420 remain untouched by this calibration. Three of 76 have repeated session IDs. All 1,672 result rows (76 × 22 conditions) pass storage/delivery caps and paired-condition checks. No dialogue is redistributed. [Exact ZIP encoded as Base64](../../archive/evidence/continuity-calibration-2026-12-20.zip.b64) and [manifest with aggregates](../../archive/evidence/continuity-calibration-2026-12-20.json) are permanent evidence, not a replacement for independent replication.

Mean delivered gold-turn recall (%), first calibration, TF-IDF reader:

| Storage ceiling | Recency | IDF salience | Interleaved salience |
|---:|---:|---:|---:|
| 8 KiB | 3.95 | 0.00 | 0.00 |
| 32 KiB | 22.63 | 0.00 | 1.32 |
| 128 KiB | 71.69 | 10.53 | 15.39 |

Full compressed history: 81.23% TF-IDF and 75.11% BM25; mean archive 156,501 bytes (unmatched). Reset yields zero retrieval. All deliveries use the same 8 KiB cap. At 128 KiB, interleaved salience retrieves a gold session in aggregate at 69.82% (TF-IDF), yet retrieves only 15.39% of gold turns: session recall cannot substitute for evidence retention. IDF/coverage turn recall is poor already **at storage**, before reader retrieval; this is not a semantic-decoding failure. The simple salience objective can favor long turns, while interleaving prioritizes coverage of sessions rather than required evidence. This is an empirical calibration diagnosis, not a proof about the cause or a scientific novelty claim.

Before testing a typed representation, add a stronger conventional baseline:
greedy marginal weighted lexical coverage per estimated compressed byte
(`density`, no question/label input). This draws on established
[budgeted maximum coverage](https://doi.org/10.1016/S0020-0190(99)00031-9)
and [submodular summarization](https://aclanthology.org/P11-1052/).
It uses singleton compressed byte costs as estimates; the actual packed
archive is capped by the same independent wire-size check. No approximation
guarantee is claimed for the global compression/prefix heuristic. Evaluate
only on the same 80 calibration IDs; the 420 reserved cases are not opened
for performance evaluation. Even a gain would be a baseline result, not
an ESI law. Dense retrieval and official expansion/time-aware methods are
still required for a credible downstream semantic representation study.
