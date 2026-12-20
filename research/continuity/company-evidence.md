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
