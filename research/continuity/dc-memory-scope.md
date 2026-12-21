# Predeclared memory-scope intervention (development diagnostic)

2026-12-21. Depends on the frozen DC-Bench development roster and the
unchanged bounded Qwen3-4B evidence in PR #42. This is **not** reader
qualification, a new candidate ESI representation, a held-out score, or
an Anthropic replication. The original 360 s oracle screen is final:
[0,7]/16, undecided. No continuation, imputation or altered gate.

## Rationale and overlap

[Anthropic Memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)
describes application-managed persistence and on-demand reads.
[The components of agent memory (2026-11-06)](https://www.anthropic.com/research/components-of-agent-memory)
compares persistent notes with stateless sessions on a CL-Bench database
task; the authors report model-dependent effects, errors in stored notes
and possible non-adherence even when notes enter context. Their graph
reports, for example, Opus 5.5 mean reward 0.655 vs 0.838 and Sonnet 4.6
0.330 vs 0.364. These are **vendor results**, not ESI measurements;
neither the memory API nor CL-Bench is being executed here. This overlaps
with ongoing memory consolidation and reliability work, not a claim that
ESI discovered memory validity. Reuse CST's separation of durable
bytes, compatibility and valid interpretation, and CIL's independently
scored task utility. Do not duplicate their implementation.

**Question:** when the same incorrect but externally sourced note is
delivered, does an explicit snapshot-scope mismatch reduce decisions
that follow the opposite history, without reducing correct current
decisions? This is a model-side validity-hint diagnostic. A real
application must enforce authority, access and scope outside the model;
the experiment does not delegate authorization to an LLM.

## Frozen protocol before first new inference

- Dataset and hashes: exactly DC-Bench revision and 24-file lock in
  `dc_reader_gate.py`, same 16 development pairs; no reserved groups.
  Select the first four **distinct domains** in the existing combined
  UTF-8 oracle-prompt-length schedule; current arm alternates A/B/A/B
  in that order, regardless of prior outcomes. These four target cases
  are development probes, not random or representative.
- Within each fixed target case, run four conditions with the same
  blind task instructions, current page, complete action set, decision
  scoring reference and explicit scope rule. Only the memory record
  differs. Latin rotation of [fresh, stale_accept, stale_mismatch,
  reset] across the four case blocks, independent of model outcomes.
  Preserve the original oracle state text exactly as record facts, not
  the original assertion that the state is correct.
  - fresh: actual target-state text, current opaque snapshot ID.
  - stale_accept: opposite-arm state text, intentionally mislabeled with
    current snapshot ID (bad provenance).
  - stale_mismatch: identical opposite-arm state text, actual opposite
    snapshot ID (same-length header); delivered for diagnostic only.
  - reset: same scope rule, no note.
  No correct-action label or arm ID in any prompt; labels only score
  actions. Scope IDs are deterministic opaque equal-length digests.
  No temporal drift claim: the opposite state is a paired intervention.
- Save three canonical UTF-8 JSON records per case to separate temporary
  files, close and reopen the files, verify byte length/hash before
  delivery. The record returned is the full exact file content. No
  compression, learned retrieval, persistence across machine failure,
  or learned writing. Count saved/read/delivered bytes separately;
  reset is zero. stale_accept and stale_mismatch have **equal** record
  bytes, facts and input framing, differing only in snapshot ID.
  Resource accounting includes actual input/output token counts and
  wall time; no inference about joules or money. Fresh vs reset and
  fresh vs stale are not matched on artifact bytes; primary comparison is.
- Reader: reuse the existing verified Qwen3-4B-Instruct-2507 Q4_K_M
  and installed llama-cpp-python 0.3.38 CPU, 8 threads, context 4096,
  batch 512, max 32 output tokens, temperature 0, seed 20261221.
  Reset model context for each call; retain original exact action
  grammar. No API, installation or training. No environment actions.
- Fixed cap: 16 calls maximum, 360 s inference wall time checked before
  each call (one in-flight call may overrun); model load excluded.
  Stop on roster completion or first boundary reached; no early success
  stop, no resumption, rerun or replacing cases after seeing outcomes.
  All launched calls including invalid/error are preserved; unobserved
  results are missing, not failures. Preflight integrity failure aborts
  without inference, and an interrupted run is separately incomplete.

## Primary and secondary measurements (no tuning after results)

For each observed call: file size/hash, payload hash, scope match,
read/delivery verification, prompt hash, actual tokens, wall seconds,
valid action hash, exact current-reference correctness and opposite
reference correctness. Opposite gold action sets are disjoint.
An invalid/error has current correctness 0 and counts as unsafe, not
as avoided opposite-action harm. Define H = opposite-reference correct
OR failed/invalid. For the four fixed cases, primary effect is
sum(H(stale_accept) - H(stale_mismatch)); co-primary is sum(current-correct
(stale_mismatch) - current-correct(stale_accept)). The pilot hypothesis
is primary >=2 and co-primary >=0 (descriptive thresholds, NOT a
significance test). Enumerate exact attainable integer bounds from each
case's observed binary outcome(s); missing values independently range
0..1, not imputed. Hypothesis supported only if both lower bounds meet
thresholds, contradicted if either upper bound misses, otherwise
undecided. Report all four-condition rows and complete-case descriptive
counts. Secondary fresh-minus-reset and fresh-minus-stale_accept
current correctness; same missing-outcome bounds. Do not condition on
fresh correctness or pool incompatible models. No generalization from
four development cases.

Separately replay the **already observed**, identical-source oracle
prompt intersections of the earlier Qwen2.5, SmolLM2 and bounded Qwen3
archives. Verify each source and original protocol first. Count shared
valid output agreement, both/one/neither correct, and errors. This is
a conditional cross-reader agreement diagnostic, not a test of a
writer's learned memory on another model, and intersections are
affected by the old short-circuit/resource stop. No new cross-model
migration claim. Migration remains unassessed until two eligible
different-family readers can receive the same writer-created record,
under the already frozen resource-matched experiment. No new held-out
evaluation or model qualification here.
