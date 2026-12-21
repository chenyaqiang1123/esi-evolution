# DC-Bench: offline reader qualification

**Status: published delivery audit complete; Qwen complete, SmolLM2 stopped early for runtime; joint gate failed.**

This is a prerequisite for the single knowledge-continuity experiment, not a
new benchmark, memory method, or test of ESI. See [Issue #32](https://github.com/chenyaqiang1123/esi-evolution/issues/32#issuecomment-7898366599)
for the protocol fixed before inference.

The [DC-Bench paper](https://arxiv.org/abs/2612.01503), dated 2026-12-01,
explicitly lists reliance on one policy model and one L1 reader as a
limitation. Its controlled synthetic applications and fixed histories are
not deployment traces. Reuse its published full action choices, true-state
oracle prompts and blind prompts. The previously audited [published
calibration](dc-bench-calibration.md) is the source comparison, not a new
inference result.

## Fixed protocol

- Dataset: `dc-bench-memory/dc-bench`, revision
  `52512929c51b722a80d0b452dd6af67c07d3f8c7`; 24 locked files cover
  every pair, oracle arm and blind arm. Pair files reuse the exact hashes
  of the previously verified calibration. For all 800 pairs, the two
  oracle label sets are disjoint, the available action sets are identical,
  and removing exactly the supplied-state block yields the byte-identical
  blind prompt. No cache, writer, raw history or future label is added.
- Development groups are those whose SHA-256 of
  `esi-dc-split-v1:<domain>:<task_id>` modulo 5 equals zero. In each domain
  rank development groups by SHA-256 of
  `esi-dc-reader-gate-v1:<domain>:<task_id>`, take two and choose one
  pair per group by the corresponding hash of the pair ID. Development:
  71 of 364 observed domain-qualified task groups; 293 reserved.
  The gate uses 16 different development task groups in eight domains.
  All records are public, so this is a holdout discipline, not a claim
  of independent hidden test data.
- Models: Qwen2.5-1.5B-Instruct and SmolLM2-1.7B-Instruct, each from
  its official GGUF repository at the exact model revision and SHA-256
  recorded in code. Quantization Q4_K_M, CPU only. Use the source prompts
  unchanged, model chat templates, greedy grammar-constrained action IDs
  (all available choices), 4096 context and up to 32 generated tokens.
  Reset state before each call; no carried KV prefix.
- Each model processes 32 oracle arms plus 16 unique shared blind prompts.
  Paired correctness requires both A and B correct. Any blind prediction
  can be correct for at most one arm, hence blind pair success is zero by
  construction; arm-level accuracy is descriptive. The oracle contains
  correct information deliberately; the model can still fail to apply it.
  With less than 4/16 oracle pairs or any failed/invalid call a reader
  does not qualify. This is a deliberately modest engineering gate, not
  an inferential threshold or an asserted upper bound on memory accuracy.
- Record outcomes, time, prompt/output token counts, model/runtime identity,
  and SHA-256 digests of prompts and action strings (no raw outputs or
  source content redistributed). Inference is separate from deterministic
  evidence validation: CI can recompute each score from the source gold
  action digests and verify roster, but does not re-run inference.
  Local token counts are not total energy; elapsed time is descriptive and
  can be affected by shared CPU load. No external API, paid resource,
  or private data.

## Reproduction

The pure validation path uses Python 3.12 and the standard library.
To repeat local CPU inference install the optional isolated inference
runtime (do not change core project dependencies). The run used
`llama-cpp-python==0.3.38`, `numpy==2.5.5`,
`diskcache==5.6.4`, `Jinja2==3.1.6`, `MarkupSafe==3.0.4`,
`typing-extensions==4.16.0`. A CPU wheel was obtained from the
[llama-cpp-python CPU wheel index](https://abetlen.github.io/llama-cpp-python/whl/cpu).
Download the two exact GGUF files by repo/revision/file in
[the runner](../../experiments/continuity/dc_reader_gate.py); no weights
are stored here. The runner verifies each weight file's size and SHA-256.

```sh
python -m unittest discover -s tests -p test_dc_reader_gate.py -v
python -m experiments.continuity.dc_reader_gate /tmp/dc-reader --download
# After installing the optional model runtime:
python -m experiments.continuity.dc_reader_gate /tmp/dc-reader \
  --model qwen --model-dir /path/to/weights --threads 4 --output qwen.json
python -m experiments.continuity.dc_reader_gate /tmp/dc-reader \
  --model smollm --model-dir /path/to/weights --threads 4 --output smollm.json
```

Do not treat differences across CPU/hardware builds as bit-for-bit
prediction reproducibility. The archived output is checkable evidence
of this run, not a guarantee of identical model inference elsewhere.

## Consequence for the strong baseline

The upstream implementation at
[`ccd5fca193e3a46cee8efc6b01b6244ac179dd36`](https://github.com/dc-bench-memory/dc-bench/tree/ccd5fca193e3a46cee8efc6b01b6244ac179dd36)
already combines field records and action/outcome events with a recent
raw window; merely introducing a typed field/event record is not novel.
Its web and modality memory writers also use a model-tagged state cache
to avoid silently reusing one actor's output for another. We should reuse
these paths and isolate writer cache namespaces by exact model/version,
not write a second ledger implementation. The ESI/CST/CIL comparison
would need a distinct intervention (explicit validity/provenance verified
against observed history, with their entire byte cost counted), identical
delivered byte budgets, fixed qualified readers and a strong ledger
control; a difference in encoding shape without these controls would not
establish knowledge-continuity advantage. No writer has been run here.

### Actual resource calibration (published representations)

For all 800 pairs, independently verified and measured the UTF-8
`state` fields in the released DC-Ledger and ReSum-fixed L2 prompts.
All 3,200 arm prompts become the exact corresponding blind prompt
when their memory state block is removed. Action sets and gold labels
also match. No model is run or filtered in this measurement.

| Delivered state payload | DC-Ledger | ReSum-fixed |
|---|---:|---:|
| Median bytes per arm | 15,198.5 | 6,714.5 |
| Maximum bytes per arm | 42,789 | 13,509 |
| Both arms fit 4 KiB | 0/800 | 199/800 |
| Both arms fit 16 KiB | 445/800 | 800/800 |
| Both arms fit 64 KiB | 800/800 | 800/800 |

The 16 KiB hypothesis cannot compare the original published ledger
success scores with a capped candidate: 355 pairs exceed that budget
in at least one arm. Do not exclude those pairs or truncate published
state after the fact and call it the same method. Rerun the strong
controls using a predeclared resource limit. Payload excludes outer
protocol/schema overhead, any separately persisted state, writer work,
and read/creation compute; it is not a total resource cost. These
published bytes are not new evidence of memory advantage.

Reproduce both the input checks and resource result:
```sh
python -m experiments.continuity.dc_reader_gate /tmp/dc-reader --download \
  --delivery-audit dc-delivery.json
cmp dc-delivery.json archive/evidence/continuity-dc-reader-delivery-2026-12-21.json
```
Evidence: [derived delivery-byte audit](../../archive/evidence/continuity-dc-reader-delivery-2026-12-21.json),
[locked published prompt inputs](../../experiments/continuity/dc_reader_gate_delivery_inputs.json).

## New local-model result (2026-12-21)

Two official Q4_K_M weights were verified by exact SHA-256 before inference.
Both ran concurrently on an Intel Xeon Platinum 8573C, CPU-only, 4 threads
each. The resource stop was not specified in advance: after the runtime
became impractical (the last completed SmolLM2 prompt took 132 s), its
process was interrupted, with the unobserved calls left explicitly
unobserved. Do not treat the partial checkpoint as a complete sample.

| Model | Calls completed | Oracle paired successes | Failed/invalid calls | Gate |
|---|---:|---:|---:|---|
| Qwen2.5-1.5B-Instruct | 48/48 | 0/16 | 0/48 | failed |
| SmolLM2-1.7B-Instruct | 38/48 | 0/13 completed (at most 3/16 possible) | 0/38 | cannot pass; incomplete |

Qwen's oracle arm score was 5/32 vs 9/32 blind, 43,290 prompt tokens and
186 completion tokens. The 48 calls summed to 1,057 elapsed seconds.
SmolLM2 had 13 oracle pairs with both answers observed; all failed.
Even if **every** remaining oracle answer is correct, its final paired
success is at most 3/16, below the predeclared 4/16 gate. No claim of
a complete SmolLM2 run or comparative model performance. Stopping the
run reduces secondary descriptive evidence; it does not reverse the
logical qualification outcome. CPU wall-time was contended and not a
measurement of energy or model efficiency.

The two-reader gate therefore cannot pass. Do not proceed to a claimed
cross-reader memory benefit, tune the held-out roster, or infer that
ESI fails. This tests the ability to make decisions with known correct
state under these particular quantized models, chat templates and
constrained decoding. It does not measure memory quality. The
next capacity sweep should use more capable, independently sourced
local models; separate an oracle-only qualification from unneeded
blind-pair generation (already zero by construction), predeclare any
resource-time ceiling and prohibit paid APIs. Preserve the same reserved
groups. No new company telemetry or physical joules were measured.

Evidence: [Qwen complete](../../archive/evidence/continuity-dc-reader-gate-2026-12-21-qwen.json),
[SmolLM2 incomplete](../../archive/evidence/continuity-dc-reader-gate-2026-12-21-smollm-incomplete.json).
CI validates the 86 observed calls without new inference, checking
each digest-derived exact score and the mathematically attainable
upper bound for the incomplete prefix. Missing calls are not counted
as observed errors or successes.

## Bounded oracle feasibility (2026-12-21)

[Protocol recorded before inference](https://github.com/chenyaqiang1123/esi-evolution/issues/32#issuecomment-7900466138).
This is an acceleration of the **development prerequisite**, not a change
to the primary equal-resource hypothesis, held-out split, or original
full qualification result. Reuse the same 16 pairs selected from two
development task groups per domain, exact source prompts and full action
sets. Sort by the sum of A/B oracle UTF-8 prompt bytes, then domain and
domain-qualified pair digest. Run A, then B only if A succeeds; no new
blind calls because disjoint answer sets make paired blind success zero.
An incorrect/invalid A already makes the corresponding paired outcome zero.

At each completed call, L counts pairs with two correct oracle decisions;
U = 16 minus pairs with at least one observed incorrect oracle decision
(or invalid/failed call under the fixed scoring protocol). Every completion
of the **unobserved** decisions has paired success in [L,U].
Stop at L >= 4 or U < 4; an undecided run stops at the predeclared
360-second inference wall budget, checked before each call, so the final
call may overshoot. The predeclared schedule does not select tasks from
model outcomes; early stops are not a full-roster accuracy estimate.
Even L >= 4 does not establish the original zero-invalid-call criterion
for unobserved prompts. A resource stop with bounds crossing 4 is
inconclusive, not a failure.

Historical replay (not new inference; no replay-time limit) verified
against the original pinned input and original scored archives:

| Prior model | Original observed calls | Replayed calls | Bounds | Replay outcome |
|---|---:|---:|---:|---|
| Qwen2.5-1.5B | 48 (32 oracle) | 16 | [0,3] | Cannot reach 4 |
| SmolLM2-1.7B | 38 (26 oracle) | 6 | [0,13] | Missing scheduled archival observation |

For Qwen, these 16 recorded calls use 11,110 input tokens, versus
29,987 in all 32 original oracle calls (63.0% fewer within this
**replayed subset**). This does not measure new inference latency or a
speedup on a different model. SmolLM2's original [0,3] bound remains
valid; the reordered replay cannot impute the missing observation.
See [derived replay](../../archive/evidence/continuity-dc-reader-stage-replay-2026-12-21.json).

Reproduce the historical replay on the pinned dataset:

```sh
python -m experiments.continuity.dc_reader_stage /tmp/dc-reader --download \
  --replay archive/evidence/continuity-dc-reader-gate-2026-12-21-qwen.json \
  archive/evidence/continuity-dc-reader-gate-2026-12-21-smollm-incomplete.json
```

Additional overlap check: [Grynets et al., arXiv:2611.16143](https://arxiv.org/abs/2611.16143)
reports an audited migration-agent memory evaluation where a
reference-grouped split and a strong copy baseline materially change
the apparent effect of memory (abstract-level evidence).
Therefore preserve the group-level reserve and report strong verbatim
controls; neither sequential screening nor explicit evidence grading
is itself a novel ESI claim.

### New Qwen3-4B observation (development only)

Ran the [Qwen3-4B-Instruct-2507 non-thinking checkpoint](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507),
in the [third-party Q4_K_M quantization](https://huggingface.co/bartowski/Qwen_Qwen3-4B-Instruct-2507-GGUF/tree/ae44f08e1392f39c0e474af10c3ff8355c8b6688)
pinned in the module. The 2,497,280,736-byte weights passed SHA-256
verification before inference. CPU-only Xeon Platinum 8573C, 8 threads,
Python 3.12.16, llama-cpp-python 0.3.38, identical original chat completion
parameters and action grammar. Separate model acquisition/loading is
outside the predeclared inference clock. No paid API, no energy sensor.

| Calls | Oracle paired success bound | Irrecoverable pairs | Invalid calls | Input / output tokens | Inference wall seconds | Outcome |
|---:|---:|---:|---:|---:|---:|---|
| 14 | [0, 7] / 16 | 9 | 0 | 8,663 / 43 | 362.827 | undecided, time limit |

Ten A arms were observed (five correct), four B arms were observed
(none correct); the last A is correct but its B is unobserved.
B is omitted after a failed A by design, so A vs B success proportions
are **not comparable** as estimates of arm difficulty. The 360 s limit
was checked before calls, with a final 2.827 s overrun as permitted.
All 14 observed identities, correct-action digests, counts, adaptive
schedule and time bounds independently verify against the locked source.
The [new per-call hashed evidence](../../archive/evidence/continuity-dc-reader-stage-qwen3-2026-12-21.json)
is not a full sample or inference replication.

This run did not establish oracle feasibility, but its upper bound is
still >= 4, so do not label the model ineligible or conclude that it
cannot ever pass. The original two-reader gate remains unmet; no ESI
candidate, held-out test, or cross-reader effect is claimed. The
subsequent free/local reader choice should be more capable, and must
retain the frozen task roster and compare paired outcomes, with the
capacity budget and exact model pinned before more inference.
A larger local runner would reduce CPU prefill bottlenecks; no
automatic purchase or use of paid compute is permitted.

Verify the archived observations without inference:
```sh
python -m experiments.continuity.dc_reader_stage /tmp/dc-reader --download \
  --verify archive/evidence/continuity-dc-reader-stage-qwen3-2026-12-21.json
```
For fresh inference, acquire and verify the exact GGUF in MODEL, install
`llama-cpp-python==0.3.38` (CPU build), and use
`--model /path/to/Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf --output new.json`.
A time-capped rerun need not observe the same number of calls on different
hardware. CI validates the archived evidence, not fresh inference.

See the [industry cross-check update](company-evidence.md#2026-12-21-training-inference-and-agent-state-are-different-contracts)
for the related CST/CIL contract and DeepSeek, MiniMax, Moonshot and Google
engineering boundaries.

## Evidence verifier correction after independent review (2026-12-21)

Reviewed fixed head [1e5c4c1](https://github.com/chenyaqiang1123/esi-evolution/commit/1e5c4c126e45a835a7b389c8b2260451f0a1bed9).
Reproduced the reported defect before editing: on the original verifier,
13 synthetic scheduled A rows with `status="not_run"`, false correctness,
null action/usage, and fabricated elapsed/launch values passed both
`inspect` and `verify`, changing the unobserved [0,16] bound to the
incorrect [0,3] and `threshold_impossible`. These are adversarial
unit-test fixtures, not model observations.

The correction keeps the original roster, short-circuit schedule,
threshold 4, 360-second between-call stop and permitted final overrun.

- Only the four actually emitted observation statuses (`ok`,
  `invalid_output`, `RuntimeError`, `ValueError`) are valid. Unknown,
  skipped, not-run and canceled placeholders are rejected, not counted
  as observed failures. An unexecuted scheduled arm is absent; the
  inspected observed prefix alone defines [L,U]. A returned invalid
  output or a caught inference exception is an attempted failure under
  the original protocol. Its unavailable token usage remains unknown.
- Verify action digest shape, candidate membership, both exact reference
  matches, strict integer token counts, positive prompt count, completion
  at most 32 and prompt+completion at most 4096. Successful calls require
  nonzero completion; exceptions cannot claim a returned action/usage.
  New reports include the returned finish reason; inconsistent status /
  reason / action is rejected. The original reports lack finish reason,
  so their historical status is not independently inferred from it.
- Check model source and typed runtime configuration, including known
  archived Qwen chat format/digest; newly recorded batch thread count
  must equal the fixed/specified thread count. Preserve the exact
  legacy Qwen3 and Qwen2.5 report identities and the incomplete SmolLM
  checkpoint with its missing actual runtime metadata. Legacy exceptions
  are allowed only for the canonical object digests anchored to this
  reviewed head. CI additionally checks the **raw SHA-256** of all five
  original reader archives. Strict JSON parsing rejects duplicate keys
  and nonfinite constants.
- The original Qwen3 timestamps imply no overlap and no launch at/after
  360 s. The last reported launch + inner call duration is 362.824383 s,
  total inference wall 362.827481 s, inner duration sum 362.794278 s.
  They measure different boundaries (reset/grammar/checkpoint overhead);
  this is a consistent lower bound on completion, not proof of a full
  continuous timing trace. We do not invent a retrospective allowed-gap
  threshold. New timing format `launch-return-v2` explicitly records
  actual return offsets on the same monotonic clock and checks ordering,
  non-overlap, duration containment, prelaunch limit, final elapsed
  time and stop reason. Inter-call and terminal gaps (including overhead
  or scheduler delay) count toward the wall budget. A time stop with
  zero actual attempts is unknown [0,16], not failure. This is an
  evidence-format revision, **not** a new experimental protocol.
- New inference outputs reserve an exclusive checkpoint named
  `<output-filename>.partial.json` (including the output extension).
  Existing final, new partial or legacy partial paths including dangling
  symlinks fail closed. A partial is explicitly marked `in_progress`
  and is not a completed observation report. File snapshots are written
  to temporary files in the same directory and fsynced; checkpoint
  replacement is atomic, final publication cannot replace an existing
  file. This is local no-clobber behavior, not a power-loss guarantee
  or protection against an attacker with filesystem write access.

**Regression and source revalidation (no LLM execution).** Python 3.12.16,
standard library only, 67 passing tests + 1 optional native simulator
skip (68 total); 20 reader-specific tests. Re-acquired and verified the
40 locked source files (104,206,690 bytes). Independently rechecked the
five original archive byte digests, Qwen2.5 full 48-call report, SmolLM2
38-call incomplete checkpoint and both historical replay output and
delivery audit (both byte-identical). The original actual Qwen3-4B
14-call observation verifies exactly: [0,7]/16, 9 irrecoverable pairs,
zero reported invalid, 8,663/43 observed tokens, 362.827 s,
**undecided**. No result or source lock changed.

The verifier checks consistency of reported evidence against fixed
identities, schedule and external references. It cannot authenticate
whether a self-reported future exception or model invocation happened,
re-tokenize the historical prompts without the exact runtime/model,
independently derive the archived template fingerprint from weights,
establish SmolLM actual runtime from its missing metadata, or verify
wall-clock measurements cryptographically. A structurally valid newly
created report is not an authenticated inference result. No new model
installation or inference, published candidate, held-out evaluation,
or changed classification. Remote CI must be checked for this exact
new head rather than relying on the green checks for 1e5c4c1.
