# Public company-model evidence: TAE-Bench

**Status:** reproducible external observational reanalysis, not a causal ESI test.
This complements, rather than replaces, the continuity experiment (controlled
handoff, drift and resource-matched baselines).

## Sources and frozen scope

[TAE-Bench](https://github.com/SeerRay-Lab/TAE-Bench) publishes results for
27 models on 191 tool-agent tasks via a common harness, tools and configured
budget. The analysis pins revision
`49eab40a97561740b8590a7b8e672ab584dad2cc`, validates SHA-256 of
`results/per_task.csv` and `results/summary.csv`, and cross-checks all 81
model/stratum summary rows against the 5,157 per-task rows. Select **every**
published model whose name starts with DeepSeek, MiniMax, Kimi or Gemini
(8 models, 1,528 rows), rather than choosing winners. Names are the upstream
report labels, not guarantees of current endpoint identity. There are 148
routine and 43 strategic tasks. This is analysis of published runs; no
proprietary company telemetry, new model inference or API spending is involved.

## Results

| Upstream model label | Correct / 191 | Mean tool calls | Reported mean tokens (millions) | Effective call rate on successes |
|---|---:|---:|---:|---:|
| DeepSeek-V4.1-Flash | 138 | 60.22 | 5.05 | 35.2% |
| Gemini-3.8-Flash | 112 | 57.16 | 2.72 | 39.0% |
| Gemini-4-Argon | 141 | 21.11 | 0.98 | 64.7% |
| Gemini3.1 Pro | 81 | 47.72 | 2.14 | 49.3% |
| Kimi-K3 | 131 | 49.91 | 4.92 | 52.6% |
| Kimi-K3.1-Pro | 162 | 39.52 | 1.73 | 47.8% |
| MiniMax-M3 | 112 | 61.98 | 7.47 | 36.9% |
| MiniMax-M3.1-Flash | 106 | 55.33 | 5.25 | 41.2% |

- Within these eight, Argon and Kimi-K3.1-Pro are nondominated for accuracy
  versus mean tool calls and for accuracy versus reported mean tokens.
  Kimi-K3.1-Pro solves 28/43 strategic tasks versus Argon's 17/43.
- DeepSeek-V4.1-Flash and Argon both solve 122 tasks. DeepSeek uses 24.45
  more calls per common successful task on average (median 21); the
  descriptive 95% task-resampling interval is [21.61, 27.42].
  On 121 common successes with defined effectiveness, Argon's effective
  rate is 30.19 percentage points higher (resampling range [26.92, 33.53]).
- Argon and Kimi-K3.1-Pro both solve 135 tasks; Argon uses 9.15 fewer
  calls on average (resampling range [7.05, 11.19] fewer), while Kimi
  solves 27 tasks Argon does not and Argon solves six Kimi does not.
- Only 44 tasks are solved by all eight. Mean calls on this subset are
  14.55 for Argon, 22.41 for Kimi-K3.1-Pro, 33.66 for MiniMax-M3 and
  36.09 for DeepSeek-V4.1-Flash. This conditions on shared success and
  may select easier tasks. Report the full-task results alongside it.

The archive includes all 28 pairwise comparisons, counts of discordant
successes and unsuccessful runs, missing effectiveness denominators, strata,
and aggregate calls/tokens per success including failed attempts. Tool calls
exclude submit_answer under the source definition. Effectiveness is a
conditional source metric, not a direct observation of internal reasoning.
Reported tokens combine input, cache read/write, output and reasoning across
all runs according to source definitions; they are not per-task measurements,
normalized tokenization, compute, latency, money or joules. Do **not** pair
token counts by task or infer hardware energy from them. The resampling
interval measures sensitivity to task composition; no independent repeated
model runs exist in this table, and it is not a population/generalization CI.
No causality, internal architecture ranking or universal model ranking follows.

## Company-published technical evidence (separate evidence classes)

| Provider | Primary source and scope | Permitted interpretation |
|---|---|---|
| Google | [Measuring the environmental impact of AI inference](https://cloud.google.com/blog/products/infrastructure/measuring-the-environmental-impact-of-ai-inference): 0.24 Wh (864 J) median Gemini Apps text prompt in its reported 2025 population and system boundary | Directly relevant physical-energy measurement methodology, **not** an estimate of TAE-Bench energy or of other models. |
| DeepSeek | [DeepSeek-V4.1-Flash-1214 model card](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214) | Vendor benchmark and engineering changes may motivate controlled resource/quality contrasts; no assumption that December checkpoint is identical to the TAE label. |
| MiniMax | [MiniMax-M3.1-Flash announcement](https://www.minimax.io/blog/minimax-m31f) | Vendor-reported speed and usage-cost changes are resource proxies with a vendor-specific baseline; not direct physical-energy measurements. |
| Moonshot | [Kimi-K3.1-Pro model card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) | Long-context capacity motivates a fixed-byte handoff experiment; context capacity is not useful knowledge retained. |

Company-reported numbers are not pooled with the common-harness data.
Access to private serving logs is not assumed.

## ESI claim boundary and next experiment

- E (energy/resources): operational token and call counts vary markedly at
  similar achieved success. Physical energy remains unassessed for these
  runs; instrument hardware or use disclosed measured joules separately.
- S (structure): tool-call effectiveness is an external behavior proxy, not
  a manipulation or measure of hidden model structure.
- I (information): exact benchmark success is a task-value proxy, not a
  Shannon information estimate.
- K (knowledge continuity): unassessed: this dataset does not manipulate
  inheritance, reset, drift or model pairing. Do not report a validated ESI law.

Next controlled study: select task families from the continuity benchmark;
freeze tasks/seeds, test same-model and cross-family writers/readers with
no handoff, curated raw traces, prose and typed records under equal byte and
total probe/token budgets. Include centralized and stale-note controls,
fully reset all state, measure transfer relative to reset under drift, and
report negative effects. External observations are calibration only; establish
a stronger claim only with experimentally controlled contrasts.

## Reproduction

Download the two CSVs from the pinned raw URLs and run:

```sh
python experiments/continuity/tae_company_evidence.py per_task.csv summary.csv --output results.json
python -m unittest discover -s tests -p test_tae_company_evidence.py
```

Only derived aggregate metrics are archived. The provenance manifest and
base64 ZIP are under `archive/evidence/continuity-tae-company-local-2026-12-20.*`.
Two local runs produced byte-identical output. CI compares independently
replayed numeric results with tolerances rather than requiring bit-exact
floating-point results across platforms.

## 2026-12-21: training, inference and agent state are different contracts

Cross-check against the current public engineering practices and the sibling
research, without adding a second experimental track. The following are
vendor documentation/measurements unless explicitly identified as a CST
reanalysis; they are **not ESI-controlled experiments**.

| Layer | Published evidence | ESI research implication and limit |
|---|---|---|
| Training — recovery state | [DeepSeek 3FS pinned README](https://github.com/deepseek-ai/3FS/blob/1ef19c8e60e3f6f5efdaa95c640c5ca7969bfc03/README.md): on the 240-node production training/evaluation storage cluster, average write bandwidth 0.25 TiB/s, peak 3.23 TiB/s, checkpoint bursts approximately every 20 min. | Recovery has real resource costs. Reuse CST checkpoint analysis, and distinguish recoverable computation state from knowledge. Neither the cited measurements nor checkpoint frequency identifies semantic transfer or an optimal interval. |
| Training — model organization | [Moonshot Kimi K3 pinned architecture and report](https://github.com/MoonshotAI/Kimi-K3/tree/3cb39dfd32e51c3328e2e4b4af21341247d06c43): 2.8T total parameters, 104B activated, KDA, attention residuals and sparse LatentMoE. The vendor describes improved scaling efficiency relative to K2. | This is CIL-style conditional activation, not ESI cross-generation memory. Study organization at separately matched quality and activation budgets through CIL; no direct parameter-count-to-energy conversion. |
| Inference — exact/approximate runtime state | [DeepSeek 3FS pinned README](https://github.com/deepseek-ai/3FS/blob/1ef19c8e60e3f6f5efdaa95c640c5ca7969bfc03/README.md): production serving KV storage, ~100 PiB, mean reads 6.3 TiB/s, median request read latency 14.7 ms, reported mean hits ~95.0% (V4-Flash) and 97.6% (V4-Pro). | Runtime state reuse reduces recomputation under a compatible model, prefix and validity contract. Hit rate and bandwidth do not establish task correctness, physical energy, or cross-model semantic continuity. |
| Inference — structure determines physical access | [MiniMax MFlashKV pinned transport design](https://github.com/MiniMax-AI/MFlashKV/blob/839b4521682330b5d88a4cdbbef593831fce250f/DESIGN.md) and [2026-12-07 announcement](https://www.minimax.io/blog/mflashkv-open): 4 KiB block I/O, accelerator-driven asynchronous batches; MSA2 anticipates needed blocks two layers ahead. Vendor reports comparable time per output token to all-HBM in its M4 tests. | State-access prediction and representation jointly influence resource cost. CST already covers the I/O path; ESI must measure external task utility, not equate cheaper bytes or KV access with learned knowledge. No extrapolation to other models or training. |
| Agent — typed event sourcing | [DeepSeek Harness session documentation](https://deepseek-harness.github.io/deepseek-harness/en/reference/subsystems/session) and [pinned code](https://github.com/deepseek-ai/deepseek-harness/blob/9e7a0955611d0ce6ad198b8b750cbb90ee1d120b/packages/core/session/src/types.ts) describe a typed append-only event log, derived message history, and compaction events. | Typed events, replay and summaries are existing engineering practice. They are strong conventional alternatives; ESI cannot claim novelty merely from making memory structural. Reuse event vocabulary ideas, not their executable harness or third-party session logs. |
| Agent — model-specific state | [Kimi K3 pinned README, preserved thinking history](https://github.com/MoonshotAI/Kimi-K3/blob/3cb39dfd32e51c3328e2e4b4af21341247d06c43/README.md): the multi-turn interface requires the complete returned assistant message, including reasoning and tool calls. | A successful same-runtime continuation depends on model-specific protocol state. Compare portable, non-executable records separately from exact session replay. Do not presume an arbitrary reader reconstructs hidden reasoning or equivalent KV state. |
| Agent — changing authority | [Google Gemini API, 2026-12-03](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-api-mid-conversation-updates/): preview adds mid-conversation system instruction/tool changes while maintaining prompt-cache reuse. [Gemini Helium, 2026-12-18](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-helium/) reports >40% fewer output tokens at comparable default-thinking score to Hydrogen. | Cache validity and current semantic authority are different; efficiency must be measured against task quality and policy scope. Vendor output-token differences are not physical energy or evidence that inheritance improves decisions. |

### Direct reuse of CST and CIL (not new experiments)

- [CST main e911fc9, PR #22](https://github.com/chenyaqiang1123/Computational-State-Theory-Lab/pull/22)
  already checks DeepSeek 3FS erasure-coding layout and incorporates
  [upstream collaborator clarification](https://github.com/deepseek-ai/3FS/issues/507#issuecomment-7898857581).
  The published nominal V4.1-Flash block is 112 KiB; for a 4+2 object
  slightly above that logical boundary, each fragment is rounded to
  32 KiB, yielding 192 KiB of allocated fragments rather than the
  nominal 168 KiB. Actual deployment input length and per-read traffic
  remain undisclosed. Adopt the same separation of logical serialized
  bytes, allocated bytes, transferred bytes, and measured resource
  costs; do not count padding or cache reuse as additional semantic
  information. See [CST crosschecks](https://github.com/chenyaqiang1123/Computational-State-Theory-Lab/blob/e911fc93a31b60259c43dcee8d8d599e097c7876/experiments/exp014c/evidence.md)
  for existing DeepSeek/MiniMax/Google/OpenAI/Anthropic audits.
- [CIL main dc79a16](https://github.com/chenyaqiang1123/Composite-Intelligence-Lab/tree/dc79a168159fae60070983125e8869cf931f880d)
  provides the matched-resource, independently evaluated task-value
  contract for organization. Its current Monte Carlo demonstration uses
  stipulated model accuracies, not real model evidence. ESI's DC-Bench
  qualification and future paired reader results are empirical inputs
  CIL can reuse; do not add another simulated router here.

### Consequence for the existing falsifiable hypothesis

Do not treat training checkpoints, same-model KV blocks, a persistent
typed event log and portable task knowledge as interchangeable.
Use the already frozen DC-Bench development/holdout setup, not a new
toy benchmark. Require an unchanged action set and task reference,
an externally scoped artifact, a freshly initialized reader and its
separately measured decision quality; test the existing stale A/B
intervention under a fixed byte cap. Treat typed-event/curated traces as
real competitors as well as prose and established DC-Ledger/ReSum-fixed.
A current instruction or permission must override stale inherited
records; this is a validity condition, not an assumption that the model
will obey it. Establish any gain against matched strong controls
separately in each reader (not pooled across readers), including
creation, transfer and reading costs. A runtime-specific exact replay
is a reference only where compatible; it is not a semantic transfer
baseline for another model family.

The available evidence matches these **engineering constraints**,
not a universal ESI law. When a reader struggles to act on true supplied state, poor downstream
performance cannot be attributed to memory loss alone. Complete the
bounded oracle development screen first under the existing protocol.
This does not rule out another presentation helping the model reason. No physical-energy or
cross-vendor causal inference, private telemetry, new paid calls,
or claim of achieved candidate benefit is made here.
