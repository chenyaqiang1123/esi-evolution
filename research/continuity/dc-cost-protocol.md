# DC-Bench bounded lifecycle accounting — frozen secondary-replay protocol

This plan follows the preflight on branch `research/dc-delivery-contrast`,
parent `9917ef184217a1d0c5ec9c71e4d23695c4660342` (base main
`11fa414a50e558135214d2fa5dad93f9ce6edd3c`). It is independent of #42.
Freeze this plan, input manifest and the primary policy definitions before
joining new per-arm outcomes/costs. Only prompt schemas and delimiters
were sampled before freeze, no new source result rows were scored. Prior all-800 aggregate scores and
171-pair ledger/summary delivery results are known; **not a blind test**.
No new model, training, paid resource, or external message.

## 1. Estimands, population and stopping

H_quality: on all 171 development pairs, the lazy combination improves
paired L2 action success by at least 5 percentage points over the
strongest of the seven fixed recorded controls at the same final
16,384-byte state admission and delivery ceiling per arm. Both A and B
must be admitted and take a correct action (disjoint gold labels).
H_full additionally requires no greater complete lifecycle token cost,
persistent payload bytes, transferred payload bytes and measured elapsed
cost per paired success, under an identical feasible full resource
budget in *each* independent qualified reader. A byte cap is not a
token/compute match. The present release cannot identify H_full; the
current experiment estimates H_quality and a partial resource vector
and symbolic break-even condition, NOT a successful H_full test.

Use all 71 hash-selected development (domain, task_id) groups, 171
pairs, 342 arms, eight domains. Keep 293 task-disjoint reserved groups
(629 pairs) untouched for original prospective reader validation.
The public aggregate exposure precludes calling even the reserve an
independent blind external dataset. No fresh qualified-reader runs
available; independent validation remains blocked rather than replacing
it with another split. No task, method or cap search, no label-driven
routing, no outcome-based stopping. One data replay plus three
fixed-order repetitions of the local storage lifecycle measurement;
stop on any input/identity/roster mismatch, unexpected payload grammar,
unrecoverable acquisition or local failure, or total local storage
measurement wall >600 seconds (between complete policy runs, preserve
complete runs and mark incomplete). Acquisition: <= 600 MB pinned source
payloads; three attempts per missing file, 90 s per request, no other
data or software. Incomplete data means no primary result, never
drop an inconvenient domain/control/arm. Preserve error/invalid actions
and all cap rejections as failures, with missing reader token fields
unknown. Do not access reserve-specific scored joins.

## 2. Inputs / identity / scope

DC-Bench source revision `52512929c51b722a80d0b452dd6af67c07d3f8c7`,
[data card / CC BY 4.0](https://huggingface.co/datasets/dc-bench-memory/dc-bench/tree/52512929c51b722a80d0b452dd6af67c07d3f8c7).
Reuse three existing SHA-256 locks from dc_delivery_contrast.py for
pairs, oracle/blind prompt references, the ledger/summary payload and
L2 result files, plus existing result lock for the additional methods.
The additional 40 prompt files are pinned directly by byte length and
content identity (Git blob SHA-1 for ordinary objects, LFS SHA-256 for
six large objects) from the revision's paginated tree. Verify SHA-256
of each acquired file additionally in derived provenance.
Do not redistribute raw prompts, labels, reasoning, screenshots,
or model outputs; publish only code, source identity and aggregate
derived observations. Source flags from published results are checked
against independent reference action sets; verify full evidence file
hashes and exact arm identities, then score only development rows
(not the reserved outcomes). Author output and prompt records are
separately released, not authenticated request traces.

For ledger_events, resum_fixed and magentic_dyn require one exact
`MEMORY (kept by the agent in place of its history)\n<state>\n\n`
block and equality to blind after its removal. For the four raw
recent-history configurations require the same task, rules, decision
page, action options and gold labels. From the blind prompt split
GOAL from the rules at the first blank line, and split rules from
current decision at its 60-hyphen divider. Require the raw prompt to
differ only by a NOTATION block inserted immediately after GOAL, and a
HISTORY block inserted after the identical rules immediately before
the identical divider/current decision suffix. Charge both inserted
blocks including headings and blank-line separators, serialized
together in their original order. Reconstruct the blind by exact
removal of those blocks. This includes history-specific notation and
does not isolate representation choice from prompt template.
Validate recorded prompt SHA if present and the 200-arm roster per
domain. No truncation, recompression, or new model responses.
UTF-8 bytes of state/history block are the cap unit; database
index/metadata/page allocation are measured separately, not in the
original reference cap. If the required raw-history boundaries or
identity are not recoverable, stop the primary rather than silently
using a weaker comparator. In the all-pair denominator, an actual
invalid action or error is not a missing result.

## 3. Fixed policies and cost accounting

Seven fixed controls: ReSum-fixed, DC-Ledger, Magentic dynamic, recent
history 2k, 6k (history_budget), 12k, 24k. Each requests its own final
artifact, rejects >16 KiB, otherwise keeps and delivers it. Primary
lazy fallback: request Ledger, keep it if <=16 KiB; otherwise request
ReSum-fixed, keep that if <=16 KiB; otherwise abstain. No look at
predictions, action choices or the other arm. Additional fixed eager
retention diagnostic requests both; retains **both** only if their
sum <=16 KiB, selects Ledger if admissible, otherwise abstains (no
partial retention). It tests the two-artifact-storage constraint,
not a better alternative candidate. These are recombinations of
already authored artifacts and matching predictions; no newly routed
LLM call. Report per-policy counts for requested representations
and final artifact bytes including discarded artifacts (requests and
copy bytes, NOT actual LLM calls/output token generation, which may
share cached prefixes). Report retained payload bytes, delivered bytes,
cap rejection, observed reader attempt counts, error and invalid
counts, reported reader input tokens and known/unknown denominators.
Also report unmatched full-state score for the seven controls
descriptively; the primary has the same admitted cap per arm.

Strongest fixed control = maximum paired success on all 171 (ties:
method name order). For the primary comparison, stratified task-group
bootstrap: 10,000 draws using random.Random(20261221), domains in
source order, sorted group IDs, sample original number of groups per
domain with replacement. Keep each group's full vector of outcomes,
compute lazy rate minus **maximum** fixed-control rate on each draw.
Use indices 249 and 9749 of sorted draws. Support quality if observed
gain >=5 pp and lower >0; contradict if upper <5 pp; otherwise
undecided. This conditions on published readers and task composition.
Report all paired comparisons against each fixed control, not just
the winner. No p-value of universal superiority.

For each policy with positive paired success S, report aggregate
known observed reader prompt tokens R, retained/delivered payload
bytes and requested artifact bytes per successful pair (all arms
including failures in numerators). For lazy A vs every fixed B with
S_A,S_B>0, the inequality for unweighted total tokens per paired
success is
`S_B*U_A - S_A*U_B <= S_A*R_B - S_B*R_A`,
where U includes all unobserved writer, missing read-input, reader
output and retry token use; unknown, nonnegative, and not assumed
equal. Provide exact RHS and the intercept for U_B=0 only as a
conditional boundary, not a writer budget estimate, price, FLOPs,
or joules. Missing token values are never observed zeros.
No scalar aggregate of incompatible units or unmeasured resource.
No net-cost claim even if reader input alone is lower.

## 4. Actual local I/O lifecycle observation (not model generation)

On existing Python 3.12 stdlib SQLite, per policy and repetition
create a private temporary file-backed database (one table with arm
key, method, chosen flag, payload BLOB; primary key arm+method).
Same schema for all policies; page size 4096, DELETE journal,
synchronous FULL. All 342 arms in fixed domain/pair/arm order;
one write transaction per arm that retains any artifact (insert
only, no fabricated inserts for abstentions); commit each, record
elapsed wall for inserts+commits. Only after all writes, exactly one
indexed SELECT per arm for chosen payload; enforce byte equality to
the original and exact abstention identity (no artificial cache hit
assumptions), time reads. Then DELETE admitted rows in one explicit
transaction per arm (maintenance/expiry, no task transition or
drift claim), count deletions, time cleanup. Measure file st_size
and allocated blocks if available, page count, empty initial file,
post-insert, post-delete size and actual logical payload written/read/
deleted; journal transient size/padding, physical I/O traffic, host
energy, actual historical generation/inference latencies unmeasured.
Measure candidate materialization/access in the local replay
separately, no LLM calls. Index/query/delete durations are local
storage observations, not original system or device-resolved I/O
latency. Keep database ephemeral; no raw records archived. Three
repetitions rotate the fixed lexical policy order by 0/1/2
positions; record per-run counts, seconds and environment, report
medians; no CPU/cache reset, no performance significance claim.
Deterministic replay JSON separate from wall-time observation.
Never grade H_quality using timing.

## 5. Gate for real complete-cost, task-disjoint evaluation

Do not open reserved scored data or make new reader requests until
source model/template identities and actual generation/read telemetry
are available, two qualifying distinct readers pass the unchanged
gate, and an existing authorized runner is available. Proposed fixed
operational budgets for that prospective protocol (freeze identities
and precise cache/retry rules before execution): 16 KiB entire
persistent serialized artifact including metadata and 16 KiB memory
delivery per arm, total writer 65,536 input+output tokens per arm
including rejected work, total reader 8,192 input+output tokens per
arm, each phase <=600 s checked between calls with final overrun
recorded, all scheduled pairs retained, no prompt/action leaks.
Charge all writer/retrieval/maintenance/reader calls, produced,
stored, transferred and allocated bytes, cache/retries and measured
latency; no energy claim without meter. Full result cannot be
established using the current replay. User authorization required
before new software/models or paid resources. Do not change
previous negative findings, Qwen3-4B [0,7]/16 undecided, or #42.
