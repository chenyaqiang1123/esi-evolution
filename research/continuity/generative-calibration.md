# Generative reader calibration

PR #34 established that the fixed extractive reader was a weak evaluation
instrument: local strict exact match was 8/29 with oracle-marked turns and
8/16 with an oracle-delivered literal answer span. This follow-up evaluates
a different, instruction-tuned encoder-decoder family, not a new knowledge
transmission candidate.

## Fixed calibration protocol

- Same digest-verified LongMemEval-S and same hash-selected 80 development IDs.
  Same 31 eligible questions; now score JSON integers by their canonical
  signed decimal string as well as nonempty string references. Do not change
  prior results or inspect/evaluate the 420 reserved questions. Report
  the common 29 string-reference cohort separately.
- Reader: [Xenova/flan-t5-base](https://huggingface.co/Xenova/flan-t5-base),
  quantized ONNX encoder/decoder, revision
  `c6a1b98a4a35e1063d88edaceef4dc52cf3b2784`, derived from
  [google/flan-t5-base](https://huggingface.co/google/flan-t5-base).
  Pinned SHA-256 of both weights and tokenizer Git-blob digest checked by
  the reader. No model files redistributed.
- Three arms: reset (no memory but actual generative inference), full
  compressed history, and oracle-marked-turn diagnostic. Full history uses
  the existing TF-IDF retrieval and 8 KiB wire delivery cap; oracle uses
  the same cap but evaluator-only marked turns. Prompt is fixed; input
  ceiling 2048 tokens, removing lowest-ranked tail whole turns if needed;
  question never truncated. Oracle is not a fair competitor. Greedy
  generation, at most 48 new tokens, including EOS if emitted; no cache
  or generation state shared across questions. Record delivered bytes,
  tokens, decoder-prefix slots, cap flags, evidence recall and reader time.
- No source evidence labels or reference answers in the reader prompt;
  no prediction or conversation text in derived result files. Exact
  match and lexical F1 remain surface-form proxies, not a semantic
  evaluation or the official benchmark score. Integer support avoids
  silently ignoring the two previously unsupported items. Reset may
  produce guesses or a prior-knowledge answer, not a forced zero.
- Predeclare a calibration minimum: oracle strict exact match at least
  50% of all 31 items and at least 75% on nonempty oracle-delivered
  literal-span-positive items. The latter must have at least one item.
  Negative results are valid; CI must not fail just because the
  scientific gate fails. Do not select a new memory representation on
  these scores, even if the gate passes, without validating answer
  equivalence and resource-matched comparisons. This small development
  sample and fixed prompt do not establish general model superiority.

The three-arm design isolates decoding failure before spending compute
on representation comparisons. Model architecture, tokenizer, prompt
and input ceiling differ from the extractive reader; this is not a
compute-matched architecture comparison. Reader time is not total energy.

Run with the pinned model files and the existing isolated QA requirements:

```sh
python -m experiments.continuity.lme_generative /path/to/lme.json \
  --encoder /path/to/encoder.onnx --decoder /path/to/decoder.onnx \
  --tokenizer /path/to/tokenizer.json --output generative.json
```


## Completed local results (2026-12-20)

All 31 eligible cases scored, three arms each, 93 paired rows. Pinned
weights, tokenizer and dataset were checked; all workflow validation checks
passed locally. The gate is scientifically **negative**.

| Arm | Strict match (all 31) | Strict match (common 29) | All-case lexical F1 |
|---|---:|---:|---:|
| Reset | 1/31 (3.23%) | 1/29 | 8.02% |
| Full retrieved history | 6/31 (19.35%) | 5/29 | 33.73% |
| Oracle-marked turns | 9/31 (29.03%) | 9/29 | 47.48% |

Oracle literal-positive exact match: 8/18 (44.44%), below the fixed 75%
minimum; all-case oracle exact match also below 50%. The reader is
insufficient as a semantic candidate-selection instrument. The output cap was reached on two full-history cases
and one reset case. Across 31 full-history cases the input token ceiling
removed a total of 19 tail turns; oracle lost none. The prior extractive
and current generative runs differ in prompt, architecture, token limits
and answer support, so the common 29 comparisons are descriptive only.
The 420 holdout questions remain unevaluated. No joule or equal-compute
claim.

[Exact local ZIP as Base64](../../archive/evidence/continuity-generative-local-2026-12-20.zip.b64)
and [manifest and aggregates](../../archive/evidence/continuity-generative-local-2026-12-20.json).
Independent CI run [50643147066](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50643147066)
was still running when local evidence was captured.

## Decision: stop weak-reader calibration as the main research activity

A targeted literature check on 2026-12-20 further narrows the question:

- [LongMemEval](https://arxiv.org/abs/2410.10813) already separates indexing,
  retrieval and reading; decomposing continuity into these stages is not
  an ESI contribution.
- [MemCollab](https://arxiv.org/abs/2603.23234v2) contrasts agent trajectories
  to construct memory that transfers across model families; it reports
  negative transfer from naive sharing. Cross-model portability alone is
  not novel.
- [AFTER](https://arxiv.org/abs/2606.23127v1) evaluates procedural-memory
  transfer across tasks, roles and model backbones on enterprise tasks.
- [CICM](https://arxiv.org/abs/2609.38866v2) studies failure to use updated
  information even when recoverable internally. Do not claim that
  selection failure or old-value binding is new.
- [WebArena-Drift](https://arxiv.org/abs/2612.11614v1), submitted December 7,
  controls interface and workflow changes and evaluates memory utility,
  staleness and selective repair. The paper says artifacts will be
  released upon publication; availability of a runnable implementation
  was not established by this review.
- [LongMemEval-V2](https://arxiv.org/abs/2605.12493v1) already uses web-agent
  histories and compact evidence gathering with accuracy/latency tradeoffs.
  Its official [repository](https://github.com/xiaowu0162/LongMemEval-V2)
  is available; it is still a QA-style formulation, not direct action
  success.

Next, audit existing runnable deterministic-outcome environments before
building another benchmark. Prefer task success determined by the
environment, rather than lexical matching or a weak reader. Keep
explicitly matched total exploration/write/read resources, nonexecutable
records, fixed byte ceilings, heterogeneous replacement and paired
controlled drift in a single protocol. Include strong trace selection,
cross-model memory distillation, stale-memory repair and matched-budget
centralized baselines as applicable. The joint resource-risk boundary is
a candidate research question, not established novelty. If this joint
condition is already addressed by prior work, narrow or abandon it.


## Independent CI replay

All three workflows passed on the implementation commit. CI artifact
17372484487 has the verified GitHub ZIP digest. Compared all 93 paired
rows to the local run, matching metadata and all non-time fields except
11 field entries (three lexical-F1, four generated-token counts, and
four decoder-prefix-slot counts). Exact match counts and the failed
calibration gate are identical. Local vs CI F1: reset 8.02% vs 8.02%,
full 33.73% vs 33.02%, oracle 47.48% vs 47.57%. Do not claim bitwise
reproducibility of generated answers.

[Exact CI ZIP as Base64](../../archive/evidence/continuity-generative-ci-2026-12-20.zip.b64)
and [manifest listing the differences](../../archive/evidence/continuity-generative-ci-2026-12-20.json).

## Candidate environment triage (not another experiment)

- [MemoryArena](https://arxiv.org/abs/2602.16313v2) (ICML 2026) already
  couples memory and action across dependent sessions. The
  [preview code](https://github.com/ZexueHe/MemoryArena) merits inspection
  for executable success checks; do not claim this formulation as new.
- [XLand-MiniGrid](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4d8a58a62c1a85ebb2cbea798c2779e2-Abstract.html)
  provides existing rule-generated goal environments with changeable
  dynamics and programmatic reward. Its
  [public implementation](https://github.com/dunnolab/xland-minigrid) exposes
  rulesets, reset/step, reward and observations. First assess whether
  partial-observation textual adapters, explicit reset and matched
  exploration can implement the cross-generation drift protocol without
  leaking hidden rules or modifying task success. A package import or
  reset/step smoke check alone is not experimental evidence.
- [CICM source](https://github.com/JamesJunyuGuo/CICM) is an additional
  diagnostic reference with programmatic labels; its data license is
  CC BY-NC 4.0, so do not redistribute it in ESI. It measures update
  failures rather than executable action success.

Prefer auditing an existing environment over inventing yet another toy
dataset; assess validity, baseline strength and actual CPU feasibility
first. One high-density protocol should tie the environment to the
resource-matched cross-generation question.
