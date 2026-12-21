# Decision-critical memory: fixed published Qwen calibration (2026-12-21)

**Scope:** Issue #32, continuation of the failed answer-reader gates in
PRs #34/#35. This does not replace LongMemEval-S or the independently
replayed XLand environment/feasibility audits, and no new dataset or live
agent is introduced. It is a reanalysis of published fixed benchmark outputs,
not a new ESI law, trained model, semantic equivalence proof, or a fresh
inference experiment.

## Provenance and overlap

Oks et al., [DC-Bench: Does Agent Memory Keep What Decisions Depend On?](https://arxiv.org/abs/2612.01503),
2026-12-01 preprint, already tests paired counterfactual histories with
disjoint correct next-action sets and a shared decision state. Their
DC-Ledger is a direct competitor: choosing decision-critical typed fields
is **not novel** in itself. [Official data card](https://huggingface.co/datasets/dc-bench-memory/dc-bench),
[official code](https://github.com/dc-bench-memory/dc-bench).
The published tasks are synthetic web, desktop, mobile and tool
environments, not private real-world user logs; existing recordings and
labels are externally supplied to this project.

NVIDIA's [DejaVuBench](https://arxiv.org/abs/2612.10884) (December 2026)
also evaluates experience transfer with mid-stream changes and long task
streams; do not claim novelty merely from measuring old-memory harm.
[MemCollab](https://arxiv.org/abs/2603.23234) addresses cross-agent
abstraction and heterogeneous reuse. [Learned Behavior as Ambient
Authority](https://arxiv.org/abs/2612.07857) identifies context-scope hazards
in self-evolving agent notes; access validity must be externally enforced
rather than inferred from natural language memory. Unlike these studies, a
candidate ESI question must jointly constrain persistent serialized bytes,
separate runtime resource costs, reader replacement and a predeclared
counterfactual intervention. Novelty is still unestablished.

Read all 23 methods for which published L1 and L2 results exist across all
8 domains, not just winning methods (exclude domain-specific ablation
arms). Revision `52512929c51b722a80d0b452dd6af67c07d3f8c7`:
384 pinned files totaling 191,481,289 bytes, including full pair metadata,
reference L1 labels and published L1/L2 predictions. Each SHA-256 and
byte length is recorded in the input lock. Recompute correctness by matching
prediction to separate source reference set, with errors counted as
incorrect; verify both A/B histories, 100 pairs/domain, 25 per change type
and disjoint L2 action sets. The final observation equality is a
published metadata invariant checked here, not a new environment replay.
No raw prompt, prediction, reasoning, or per-pair label is redistributed.

Source L1 reader: Qwen3.5-9B, revision c2022362; source L2 policy and
memory writer: quantized Qwen3.8-27B, revision 6e134bae. Source L1 and L2 are
**different models AND different tasks**. No causality can be inferred from
L1/L2 differences. For each method compute the published paired criterion
(both A and B must succeed) and the cross-tab of success at both levels.
Report 8 domain, 4 change-type and 4 recall-distance strata, plus error
counts and actual reported prompt-token sums/denominators. Recall distances
use A's published distance, not a measurement of temporal drift.

## New derived result

All 73,600 source scored outputs were independently re-scored and matched
the published flags (277 reported failed calls retained); 800 pairs, 364
domain-qualified task groups, 23 methods. The aggregate result is
discrete integer data, replayed byte-for-byte locally.
No new model call, paid resource or private data. Some representative
methods are below; all 23 and all strata are in the archive.

| Representation | L1 paired recovery | L2 paired action | L1 and L2 both correct | L1 correct, L2 fails | Mean L2 prompt tokens |
|---|---:|---:|---:|---:|---:|
| Full history | 608/800 | 334/800 | 287 | 321 | 27,036 |
| Recency 2k | 191/800 | 98/800 | 73 | 118 | 2,890 |
| Recency 6k | 374/800 | 151/800 | 120 | 254 | 7,137 |
| Recency 12k | 520/800 | 251/800 | 219 | 301 | 13,159 |
| Recency 24k | 588/800 | 305/800 | 266 | 322 | 19,733 |
| ReSum fixed | 490/800 | 221/800 | 164 | 326 | 3,074 |
| Magentic dynamic | 434/800 | 223/800 | 146 | 288 | 4,934 |
| DC-Ledger | 517/800 | 300/800 | 210 | 307 | 6,160 |

The important observation is not simply a ranking: even when L1 recovers
both histories, L2 fails on 321/608 (52.8%) such full-history pairs and
307/517 (59.4%) such ledger pairs. Conversely, 90 ledger pairs succeed at
L2 despite failing L1. A retrieval/recovery metric is not a sufficient
or necessary substitute for decision utility in this two-model setup.
This supports the need for **two independently scored evaluation layers**,
not proof of an internal reasoning mechanism. No new stochastic replicates.

Change-type-specific results reveal meaningful boundary conditions:
recency 6k has only 12/200 fact-change paired decisions (6%) versus
78/200 (39%) with DC-Ledger; yet omit-change scores are 54/200 and
84/200 respectively, and full history is 82/200 on omit. These are
paired properties of published synthetic task interventions, not
ecological estimates of actual deployment drift.

The 24k history arm exceeds ledger paired action accuracy (38.125% vs
37.5%) but has over 3x reported L2 prompt tokens. ReSum-fixed achieves
27.625% with about half ledger prompt tokens. Those distinctions matter for
strong controls: select neither a weak random baseline nor the
unmatched full-history ceiling alone. Token figures are total input
prompt-token averages (including failed calls), NOT memory bytes,
writer/compression overhead, total inference tokens, money, latency,
or physical energy. The paper reports a strong ledger result; this
additional joint analysis does not claim to overturn it.

## One falsifiable next test (not yet run)

Use existing paired fixed histories only. Preserve LongMemEval's 420
reserved records, and the XLand roster unchanged. For any new DC-Bench
candidate, freeze development vs reserved task groups by a deterministic
hash of (domain, task_id) before any new inference/encoder selection.
All DC-Bench records and published aggregate results are public; no claim
of a blind or independently collected test. Do not train on the benchmark.
No source label, probe question, arm identity or future correct action
is an encoder input. No adaptation across held-out pairs.

- Main hypothesis: at a fixed UTF-8 persistent artifact byte cap, including
  schema, scope/version and provenance, plus fixed delivered bytes, a typed
  observation/transition record improves **paired L2 action utility** over
  the strongest preregistered conventional and DC-Ledger controls in
  **each** of two distinct fixed reader families. Primary cap 16 KiB,
  descriptive sensitivity 4 and 64 KiB; same clock, prompt fields, task
  and action set, cold reader sessions. Record separately writer/read
  calls, full input/output/cached tokens, elapsed time and failure counts;
  no energy extrapolation.
- Strong controls: no history, full history (unmatched persistence reference),
  recency, fixed compression, ReSum-fixed and DC-Ledger, dense retrieval;
  match actual persistent/delivery bytes and count all creation/read cost.
  Select primary conventional competitor(s) using development data only.
  If an existing method cannot be reproduced at the same resource cap,
  label it unmatched and do not claim superiority over it.
- Primary effect: at least +5 percentage points L2 paired success vs
  strongest matched control in both readers, with paired task-group
  resampling interval lower bound above zero. Report all failed calls
  as incorrect; no selective denominator. Negative or inconclusive
  outcomes are allowed. L1 only diagnostic; report interaction with
  change type, fresh vs stale artifacts (swap A/B handoff under identical
  current state, explicitly labeled intervention), and total resource cost.
  The stale test is naturally counterfactual, not a temporal drift claim.
- CST (pinned v0.3, see Issue #32) already separates state validity,
  transition representations and committed artifact identity: reuse those
  semantic boundaries and exact serialized byte accounting, not new
  storage infrastructure. CIL's resource-matched organization question
  and all-outcome paired evaluation remain the shared task-value contract;
  no duplicated routing simulator. The DC-Bench records and official
  methods are reusable inputs, rather than generated ESI tasks.

Evidence: [local derived JSON ZIP as Base64](../../archive/evidence/continuity-dc-bench-local-2026-12-21.zip.b64)
and [provenance manifest](../../archive/evidence/continuity-dc-bench-local-2026-12-21.json).
Reproduce (Python 3.12, stdlib only):
```sh
python -m unittest discover -s tests -p test_dc_bench_calibration.py -v
python -m experiments.continuity.dc_bench_calibration /tmp/dc-bench --download --output dc-bench.json
```
No new LLM inference until an approved/free local runner can execute
the fixed-reader contract. Do not use API credentials or spend money.
