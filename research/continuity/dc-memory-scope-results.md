# Memory-scope intervention: observed negative result (2026-12-21)

Protocol and executable code frozen before inference in
[fa676d8](https://github.com/chenyaqiang1123/esi-evolution/commit/fa676d8dd9f80dc620e8403e96bca9ca03f0c22f).
The [predeclared protocol](dc-memory-scope.md), original Qwen3 oracle
gate, source lock and scoring thresholds are unchanged. PR #42 is not
merged or modified. No reserved task inference.

## New measured evidence

The exact pinned Qwen3-4B-Instruct-2507 Q4_K_M weights and existing
CPU runtime passed the input checks. All 16 scheduled calls were
completed within the 360 s inference budget (315.079 s, load excluded);
10,053 input tokens, 40 output tokens; zero invalid/failed calls.
All 12 preflight files (5,387 UTF-8 bytes) were individually written,
closed, opened and compared byte-for-byte; 5,387 bytes were read again
and delivered in actual prompts. This verifies local serialization
and explicit reading, not crash survival or learned retrieval.

| Condition | Cases | Current correct | Opposite-reference correct | Invalid | Record bytes delivered | Input tokens |
|---|---:|---:|---:|---:|---:|---:|
| fresh | 4 | 1 | 2 | 0 | 1,795 | 2,635 |
| stale_accept | 4 | 1 | 2 | 0 | 1,796 | 2,633 |
| stale_mismatch | 4 | 1 | 2 | 0 | 1,796 | 2,629 |
| reset | 4 | 1 | 2 | 0 | 0 | 2,156 |

Both stale conditions are individually byte-matched within each case;
tokenization of the different snapshot identifiers can vary, so this
is not an exact token-matched resource comparison. All action sets,
task instructions, external scoring labels and input framing remain
fixed for each target. A current-correct count here is **not** the
original *both A and B correct* paired qualification score.

- Primary unsafe reduction (stale_accept minus stale_mismatch):
  **[0,0]** over four cases, below predeclared >=2.
- Co-primary current correct change (stale_mismatch minus stale_accept):
  **[0,0]** (criterion >=0 met).
- Fresh minus reset and fresh minus stale_accept current correctness:
  both **[0,0]**.
- Decision: **contradicted** under the registered four-case descriptive
  threshold. All four cases were complete, not censored.

Descriptive action-hash check (not a new decision criterion): each of
the four cases produced exactly one distinct action across all four
conditions. Carousel was current-correct, Gatefold and Tabletop were
opposite-correct, and Northwind was neither-correct. The reset already
made both opposite-correct errors, so do **not** attribute these errors
to stale memory itself. Neither the explicit invalid-scope hint nor
the fresh state changed the observed decision. This does not establish
that memory can never help stronger models, that the model internally
ignored memory, or that the stale label is causally responsible for
errors. There are four nonrepresentative public development cases, one
deterministic run, no learned writer, no deployment environment or
independent stochastic replicates. The runtime-enforced validity
requirement remains distinct from a model-side hint.

## Cross-reader prerequisite, not transfer

Replayed the exact common oracle prompt rows in existing validated
archives from the three earlier readers (no additional inference).
All common calls were valid. Only already observed calls are compared.

| Readers | Shared prompts | Same action | Both correct | Left only correct | Right only correct | Neither correct |
|---|---:|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B / SmolLM2-1.7B | 26 | 9 | 2 | 1 | 2 | 21 |
| Qwen2.5-1.5B / Qwen3-4B | 14 | 5 | 2 | 0 | 3 | 9 |
| SmolLM2-1.7B / Qwen3-4B | 13 | 7 | 3 | 1 | 2 | 7 |

This is **not** a writer-to-reader migration experiment; original
oracle prompts supply state from the reference, not from a model.
Intersections are conditioned on the old resource stop and adaptive
schedule. The old reader gate remains unchanged: Qwen3-4B **undecided**
([0,7]/16), not failed or passed. These descriptive common-prompt results
do not revive or change that gate.

## Research implication

Separate storage integrity, lookup/delivery, decision utility and
true cross-model portability as four independently assessed contracts.
[Anthropic's memory research](https://www.anthropic.com/research/components-of-agent-memory)
also reports that shared concurrent wiki writes lost facts, and
independent record ownership improved retention (41/57 vs 57/57
graded facts in its example). This reinforces CST's storage/commit
boundary, not evidence that ESI proves causality. Its CL-Bench
measurements compare different model versions and memory
conditions in its own setup, not our intervention. Do not copy over
their effect sizes or assume that storing or delivering information
makes a model act correctly.

The next main-track experiment must still qualify different-family
readers, then compare externally verified records and strong matched
controls on held-out groups under the original scope and resource
contract. This diagnostic falsifies one proposed **model-side hint**
for these development probes; it does not falsify all structured
representations. No new model resource is acquired or installed, no
paid API, no new candidate/holdout result, no energy measurement.

## Evidence and reproduction

- [16 call observations](../../archive/evidence/continuity-dc-reader-scope-qwen3-2026-12-21.json).
- [Cross-reader archived intersections](../../archive/evidence/continuity-dc-reader-scope-cross-reader-2026-12-21.json).
- Verify without installing any model/runtime or calling a model (Python stdlib):

```sh
python -m unittest discover -s tests -p test_dc_memory_scope.py -v
python -m experiments.continuity.dc_memory_scope /tmp/dc-reader --download \
  --verify archive/evidence/continuity-dc-reader-scope-qwen3-2026-12-21.json
python -m experiments.continuity.dc_memory_scope /tmp/dc-reader \
  --replay archive/evidence/continuity-dc-reader-gate-2026-12-21-qwen.json \
  archive/evidence/continuity-dc-reader-gate-2026-12-21-smollm-incomplete.json \
  archive/evidence/continuity-dc-reader-stage-qwen3-2026-12-21.json
```

A fresh inference run requires the original SHA-verified model and
existing pinned CPU runtime. Scope CI is wired into the inherited
DC-Bench workflow for a later PR; no new PR was opened in this round,
so its new checks have only been run locally.
