# Counting the lifecycle cost changes the interpretation of memory fallback

**Outcome:** predeclared quality hypothesis **undecided**; complete-cost
hypothesis **not identified**. No new model inference: paired outcomes
come from author-supplied fixed outputs; the new executed measurement
is local artifact materialization/storage/retrieval/expiry.

[Frozen protocol and input manifest before outcome join](https://github.com/chenyaqiang1123/esi-evolution/commit/b0dda49877908f1e4b929759afde53001711a930)
· [protocol](dc-cost-protocol.md)
· [deterministic result](../../archive/evidence/continuity-dc-cost-development.json)
· [local I/O observations](../../archive/evidence/continuity-dc-cost-local-io.json)
· [implementation](../../experiments/continuity/dc_cost_lifecycle.py).

## Provenance, independence and denominator

Oks et al., *DC-Bench: Decision-Critical Memory Benchmark*,
[paper](https://arxiv.org/abs/2612.01503),
[dataset](https://huggingface.co/datasets/dc-bench-memory/dc-bench/tree/52512929c51b722a80d0b452dd6af67c07d3f8c7),
revision 52512929c51b722a80d0b452dd6af67c07d3f8c7, CC BY 4.0.
All 136 required files, 395,522,385 bytes, passed the prelocked size
and Git/LFS/SHA-256 identities (40 additional prompts, six LFS objects).
Result JSON records SHA-256 of each acquired file. No raw data
redistributed. The earlier public aggregate results and the 171-pair
ledger/summary comparison were known. The 293 reserved groups, 629
pairs, have not entered the new scored join; source files contain
their published records, so do not call this a blind test.
Only 71 existing development task groups, 171 pairs, 342 independently
admitted arms were scored. All seven fixed controls are from the
same released L2 policy; for recent-history arms exact common goal,
rules, decision suffix, choices, and source prompt hashes checked.
The added history and notation blocks are charged in full; compressed
state uses the previous exact UTF-8 state-text cap excluding its
fixed wrapper. This difference is predeclared and the entire prompt
bytes and reported input tokens are also archived. A 16 KiB payload
ceiling is not an equal total token, creator or physical storage
budget. Rejected original states are **not** new truncated responses.
The actual authors' response/prompt association is source-declared,
not independently authenticated traffic.

## 1. Prespecified quality result

Each admitted arm receives its corresponding recorded action; paired
success requires both disjoint-reference responses correct. Ineligible,
invalid and errored arms fail, denominator unchanged.

| Policy | Uncapped success (fixed only) | Paired admitted | Paired success /171 | Reader attempts | Known input tokens | Retained state bytes |
|---|---:|---:|---:|---:|---:|---:|
| Eager, keep both only if total fits | — | 18 | 8 | 52 | 218,534 | 744,093 |
| Recent history 2k | 19 | 171 | 19 | 342 | 995,930 | 2,036,207 |
| Recent history 6k | 35 | 17 | 1 | 35 | 219,506 | 563,503 |
| Recent history 12k | 54 | 0 | 0 | 0 | 0 | 0 |
| Recent history 24k | 66 | 0 | 0 | 0 | 0 | 0 |
| Ledger | 65 | 85 | 32 | 198 | 1,016,787 | 2,626,801 |
| Magentic dynamic | 52 | 113 | 35 | 239 | 954,478 | 2,766,525 |
| **ReSum-fixed** | 37 | 171 | **37** | 342 | 1,008,376 | 2,141,253 |
| **Lazy ledger-first** | — | 171 | **50** | 342 | 1,427,293 | 3,437,051 |

The fixed winner is ReSum-fixed (37); lazy 50, +13/171 = **+7.602339
pp**; 25 lazy-only wins, 12 ReSum-only wins, 25 both, 109 neither.
The frozen 10,000 domain-stratified task-group resamples contrast
lazy with the maximum fixed comparator in **each draw**. Interval
[-0.657895, +11.904762] pp. The lower endpoint crosses zero; the
upper exceeds the +5 pp target. **Undecided**, neither confirmation
nor refutation. This interval concerns conditional task composition
under existing author outputs, not a prospective model effect or
universal confidence estimate. All fixed pairwise comparisons and
uncapped fixed scores in the archive. Previous ledger 32, summary
37, fallback 50 and exact 3,437,051 delivered bytes reproduce the
previous archived contrast; no new route/denominator. The 12k/24k
recency artifacts failed admission on every arm. This does not show
that optimized byte-capped recency or different compression would
fail, and the cap does not match complete writer/reader budgets.

## 2. Charging known costs and exposing unknowns

All 342 lazy and ReSum admitted arms have a reported input-token
count, including source-error/invalid outcomes (lazy 2 errors, no
other invalid actions; ReSum 0 errors, 3 invalid). The known totals
do not include output tokens, retries or cache discounts.

| Lifecycle metric (all attempts) | Lazy | ReSum-fixed | Lazy vs ReSum per paired success |
|---|---:|---:|---:|
| Requests for final materializations (replay) | 486 | 342 | +5.2% |
| Bytes of requested final artifacts incl. rejected | 6,832,025 | 2,141,253 | **+136.1%** |
| Bytes retained / delivered (each separately) | 3,437,051 | 2,141,253 | **+18.8%** |
| Reader input tokens (reported) | 1,427,293 | 1,008,376 | **+4.74%** |
| Reader attempts | 342 | 342 | -26.0% |
| Paired successes | 50 | 37 | — |

Lazy requests all 342 ledger payloads, then 144 fixed summaries
where ledger exceeds 16 KiB, choosing ledger 198 times. The 486
requests are **policy-level materializations of existing final
artifacts**, not 486 historical writer-model calls. The 3,394,974
bytes difference between requested and stored artifacts includes the
discarded oversized ledger states; not necessarily generated tokens.
There is **no total reader-call saving** versus ReSum; attempts per
success decrease from 9.243 to 6.84 only because the numerator is
the same and outcomes differ. Known input tokens per success rise
from 27,253.41 to 28,545.86. Stored/read payload per success rises
from 57,871.70 to 68,741.02 bytes. The eager-retain-both diagnostic
reduces calls to 52 but solves only 8 pairs and requests 684 final
materializations totaling 8,163,028 bytes. Low read-call totals due
to rejected tasks are not a benefit.

The frozen break-even inequality for **unweighted aggregate token
counts per paired success**, lazy A vs ReSum B:

```
37 U_A - 50 U_B <= -2,391,041
U_A <= (50/37) U_B - 64,622.729729...
```

U includes all unobserved writer calls/tokens, missing read input,
reader completion and retry tokens. No unknown was set to zero
as a fact. If U_B were zero, no nonnegative U_A could meet this
inequality; actual U_B is unknown and the inequality is not a
dollar/FLOP/energy break-even. Author prefix reuse means even
per-arm writer call totals cannot be recovered by counting final
payloads. All fixed competitors with nonzero success have exact
boundaries in the result JSON. The known resource vector is not
componentwise better than ReSum; full-token/elapsed cost, money,
energy and operational benefit remain unidentifiable.

## 3. New actual local lifecycle I/O (not historical model timing)

27 runs (9 policies x 3), 41.495 s total local I/O experiment,
Python 3.12.16, SQLite 3.55.0, Linux 6.18.64 x86_64,
Xeon Platinum 8573C, 9 available CPU threads, workspace filesystem
reported ext2/ext3 by statfs. Same schema, 4096-byte pages,
DELETE journal and synchronous FULL. Each policy run used a new
private temporary SQLite file and 342 exact-key lookups; no
external API calls, no downloaded software/model. Whole-file
size at post-commit boundaries and allocated blocks (where
available) include schema and database page overhead, not
transient journal or physical-device traffic. Every queried
BLOB was checked byte-for-byte; every admitted row was expired
with deletion count checked. No mutation of original data.

Selected policies: medians of the three runs' stage totals,
milliseconds (not median per-request latency or production SLO).

| Cost / stage | Lazy | ReSum-fixed | Eager both |
|---|---:|---:|---:|
| Copy/request and route, ms | 7.18 | 7.86 | 5.24 |
| Insert + commit, ms | 1,328.54 | 1,305.88 | 164.55 |
| 342 lookup/read queries, ms | 6.48 | 4.70 | 2.43 |
| Delete + commit, ms | 1,727.12 | 1,082.94 | 184.25 |
| Post-insert database logical file bytes | 3,772,416 | 2,457,600 | 843,776 |
| Post-insert allocated bytes | 3,776,512 | 2,461,696 | 847,872 |
| Post-delete database logical file bytes | 3,772,416 | 2,457,600 | 843,776 |
| Insert / expiry transactions (each) | 342 | 342 | 52 |

All new local actual SQL write/read/delete counts independently
match replay payload and admission counts. The allocated database
footprint is distinct from the retained state and deletion did not
shrink the database file in this workload (no VACUUM); the free
pages can be reused. Not a proof of production persistence costs.
The three lazy measured stage-sum durations range 2.3869–3.2029 s;
ReSum 2.0727–3.7147 s; no cache isolation or hardware-performance
claim. File creation/schema setup, temporary journal writes and
device flush traffic are not separately timed/accounted. Local
maintenance means **expiry deletion only**: no semantic revision,
consolidation, stale-memory detection or real agent drift control
was run. Copying prior outputs is not generating memory with a model.
The observed local copy+store+lookup+expiry durations cannot stand
in for author model generation or inference latency.

## 4. Vendor engineering connection — external evidence, not ESI measurements

- **Training:** [DeepSeek 3FS](https://github.com/deepseek-ai/3FS)
  reports the 240-node production cluster's checkpoint write bursts
  around 3 TiB/s periodically and a distinct production KV deployment.
  [Google Pathways multi-tier checkpointing](https://docs.cloud.google.com/ai-hypercomputer/docs/workloads/pathways-on-cloud/resilient-training)
  describes asynchronous host snapshots, in-cluster replication and
  cloud backup; state recovery also restores optimizer/data iterator
  state. The CST Lab already studies state validity/recovery and
  allocated vs transferred bytes. A snapshot/save request is not an
  independently committed recoverable state, and overlapping I/O
  may consume bandwidth even if hidden in wall time. Reuse the CST
  contract, not another checkpoint simulator in ESI.
- **Inference:** [MiniMax MFlashKV](https://github.com/MiniMax-AI/MFlashKV)
  documents 4 KiB accelerator NVMe I/O; [vLLM prefix caching](https://docs.vllm.ai/en/latest/design/prefix_caching/)
  keys reusable complete blocks by parent identity, tokens and
  extras; [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)
  distinguishes reused / uncached / cache-write input economics
  and notes session reuse does not guarantee a hit. These make
  estimated/actual logical bytes, allocated blocks, transferred
  bytes, and cached vs uncached tokens separate variables. Our
  SQLite pages are 4 KiB as configured, not MiniMax accelerator
  blocks or a measured GPU cost. No private or paid telemetry.
- **Agent:** [DeepSeek Harness compaction](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/compaction)
  exposes log-recorded compaction events including selected/shadowed
  ranges, provider/model, optional usage and generation limit.
  An implementation should bind writer/read costs to exactly those
  scopes; log absence is not zero cost. [Anthropic memory tool](https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool)
  delegates durable operations to the application, and its
  [memory-component study](https://www.anthropic.com/research/components-of-agent-memory)
  notes consolidation and correction consume additional computation.
  Author results support testing write/maintenance overhead, not
  proof of our hybrid's quality. [Kimi K3](https://github.com/MoonshotAI/Kimi-K3)
  specifies full prior assistant messages incl. reasoning and tool
  calls for its trained continuation interface. Its runtime
  context contract is not evidence that an arbitrary different
  model reads a note equivalently. CIL's resource-matched paired
  task-value contract and fixed competing routes apply here; no
  duplicate organization simulator.

These practices motivate logging attempted work (including discarded
artifacts), bytes by layer, usage, memory scope, and realized external
task success. They do not establish a new ESI law or convert token
counts/physical KV/checkpoint measurements into semantic continuity.

## 5. Reproducibility, checks and remaining boundary

Python 3.12 stdlib. Pin source locks, source revision and full
file identities. Run:

```sh
python -m unittest discover -s tests -v
python -m experiments.continuity.dc_cost_lifecycle /tmp/dc-inputs \
  --download --output /tmp/cost-again.json \
  --verify-io archive/evidence/continuity-dc-cost-local-io.json
cmp /tmp/cost-again.json archive/evidence/continuity-dc-cost-development.json
# New local timing observation (new file; same platform not assumed):
python -m experiments.continuity.dc_cost_lifecycle /tmp/dc-inputs \
  --output /tmp/cost-verify.json --io-output /tmp/cost-io-new.json
```

Two independent executions of deterministic replay produced exact
byte matches; final verifier separately matched the recorded I/O
counts, configuration, file sizes, timing consistency and medians.
The verifier is a structural check, not authentication of a newly
submitted timing trace. 67 unit tests passed, 1 optional native
simulator skipped (68 total; 8 lifecycle tests). Result SHA-256:
ef2911ec0172ed96e4b5cd9aaccae3360426be843b708a12d85171057e6bd7e4;
I/O observation SHA-256 baea165a58a0b9fe1381bf5fee001dac8191c0f0b97ea31e615075afe6bfe02b.

Workflow wiring added for deterministic source replay and I/O
consistency, not wall-time rerun. Branch remains independent and
unmerged, no new PR; workflow only dispatch/pull_request and has
not run on this branch. #42 head
bf7e280ed72d390b6cfd6a3d2ab8f9dcf67b4869 remains open; its 4 CI
runs previously passed but the independent read-only review is
still pending, no approval assumed. LongMemEval-S run
[50744049704](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50744049704)
succeeded; job log records Node.js 20 action deprecation (checkout
v4, setup-python v5, upload-artifact v4 forced onto Node.js 24)
and punycode warning. Core historical on-demand replay steps
skipped on PR trigger; no claim of new history replay or model run.
No CI dispatch or dependency upgrades.

**Next gate** rather than another artifact-form comparison: actual
writer usage and read completion/cache telemetry, a qualified second
reader, an authorized existing runner and a frozen independent
validation plan. The primary quality result is undecided and
known input/storage cost per success increases. Do not spend on paid
resources or download/install new software/models without approval.
Original scope-study negative and Qwen3-4B 14-call [0,7]/16 undecided
remain unchanged. No reserved reader inference or full-cost proof.
