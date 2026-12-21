# Full-cost adaptive combination — preflight and handoff (2026-12-21)

Status: **not run**. Interrupted before the next outcome join to prioritize
the independent PR #42 evidence-verifier finding. This is a feasibility
audit and draft, not a frozen outcome analysis or new model experiment.
The previous 171-pair development report and its thresholds are unchanged.

## Reviewable delivery

Base main `11fa414a50e558135214d2fa5dad93f9ce6edd3c`, existing delivery
branch head `3045ec968e5066a0ef506ba4400c4154220ea762`. It does not depend
on PR #42 or the scope diagnostic branch. Previous frozen plan:
`f4aef6d3adcd452bc04f0695fe404b43cea45b07`. The prior local run reported
59 passed and one optional skip, and a freshly acquired exact source
replay matched the aggregate archive. At recheck on 2026-12-21, zero
push or pull_request Actions runs were associated with 3045ec9. The
branch has no PR; the verification workflow is wired but not remotely
run. This is not a green CI claim.

## Resource observability

Enumerated all four pages of the locked [DC-Bench dataset tree](https://huggingface.co/datasets/dc-bench-memory/dc-bench/tree/52512929c51b722a80d0b452dd6af67c07d3f8c7):
3,247 tree entries, including directories. The published data card
describes final memory payloads and scored results with prompt tokens.
No states-cache directory, per-writer-call telemetry or full generation
cost artifact was identified in the inventory. This is a release-scope
observation, not proof that authors lack internal logs.
[Source memory implementation at ccd5fca](https://github.com/dc-bench-memory/dc-bench/blob/ccd5fca193e3a46cee8efc6b01b6244ac179dd36/modalities/memory.py)
shows shared history-prefix caching, in-flight deduplication and append-only
state files. Their actual writer computation therefore cannot be inferred
by multiplying a final state size by the number of evaluated arms.
[Source scorer](https://github.com/dc-bench-memory/dc-bench/blob/ccd5fca193e3a46cee8efc6b01b6244ac179dd36/modalities/run_v3.py)
records reported prompt tokens and errors but not full per-call
completion/cached-token/time/energy telemetry. Code was inspected, not
executed. Actual writer generation, physical/allocated storage and
complete inference costs remain unidentified. No assumption of zero
generation cost for compressed states.

## Proposed pre-outcome design (draft, not yet executed)

- Maintain the original 71 development groups (171 pairs). Preserve the
  task-disjoint 293-group reserve for the original fresh-reader
  qualification and prospective validation. All source aggregates are
  public and already seen: even the reserve is not a blind external
  dataset. Do not read reserve-specific outcome joins while developing
  the routing strategy. No change to the original cross-family gate.
- Compare ledger-first fallback, fixed ledger and ReSum-fixed, and the
  four published fixed recent-history windows (2k/6k/12k/24k) with
  identical non-memory content and all-pair denominator. Consider
  Magentic dynamic as another fixed control. First verify that payload
  boundaries and source decision identities match. Charge every
  generated artifact, including those discarded. Distinguish an eager
  two-artifact store from a lazy ledger-first store of the selected
  artifact; count both final materialization and delivery, and all
  intermediate generation in future actual execution.
- Keep 16 KiB primary persistent and delivered payload cap per arm.
  Require paired action improvement of at least five percentage points
  over the strongest matched fixed control, lower task-group bootstrap
  bound above zero, and no worse complete resource cost per paired
  success. For a real execution, freeze a finite writer and reader
  token/time budget and exact readers before opening the reserve.
  Include full input/output/cached tokens, retries and failures, all
  written/read bytes and wall time; no energy claim without meters.
- A retrospective replay can bound delivered bytes, final payload
  footprints, input prompt tokens and the break-even unknown writer cost.
  It cannot establish the full-cost hypothesis, even if its accuracy
  contrast is positive. Preserve unknown tokens and stop if telemetry
  or source identity is invalid; no imputation, no post-hoc new primary.
  The next analysis protocol must be committed before joining outcomes.

## Relevant controlled research (author results only)

[Xiong et al., ACL 2026](https://aclanthology.org/2026.acl-long.27/)
study experience addition and deletion. They report that agents often
follow similar stored experiences, sometimes amplifying erroneous or
inapplicable past behavior. Quality and relevance are separate from
retrieval similarity. Their experiment is not the ESI cross-reader
qualification or our matched-cost replay.
[Liang et al., arXiv:2611.07554v1](https://arxiv.org/abs/2611.07554)
compare later tasks with and without memory, finding that even memories
from benign contexts can lead to inappropriate generalization in later
tasks, during writing or application. Their simulated tasks and frontier
models do not identify a byte-matched representation ranking or actual
ESI transfer effect. Both motivate scoped validity tests in the existing
controlled paired benchmark; neither is new ESI empirical evidence.
Our observed local scope study remains negative and Qwen3-4B remains
undecided under its original stop rule.

No new inference, no model or software installation, no CI dispatch,
no external message. No new cost result to report.
