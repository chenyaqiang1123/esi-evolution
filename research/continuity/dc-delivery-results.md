# A delivery ceiling can reverse the observed memory ranking

[Analysis plan frozen before joining bytes to outcomes](https://github.com/chenyaqiang1123/esi-evolution/commit/f4aef6d3adcd452bc04f0695fe404b43cea45b07)
· [aggregate evidence](../../archive/evidence/continuity-dc-delivery-development.json)
· [code](../../experiments/continuity/dc_delivery_contrast.py)

## Result

In the 171 development pairs, the released ledger decisions solve 65
pairs versus 37 for the fixed summary. Requiring both original payloads
to be admissible at 16 KiB removes credit for 33 of those 65 ledger
successes. All 37 summary successes still fit. This accounts exactly
for the change from a 28-pair lead to a 5-pair deficit.

| Maximum delivered state per arm | Ledger pairs fitting | ReSum pairs fitting | Ledger successes | ReSum successes | Difference, pp |
|---|---:|---:|---:|---:|---:|
| 4 KiB | 0 | 51 | 0 | 11 | -6.43 |
| **16 KiB** | **85** | **171** | **32** | **37** | **-2.92** |
| 64 KiB or uncapped | 171 | 171 | 65 | 37 | +16.37 |

Every row uses 171 pairs, requiring both correct decisions with disjoint
gold actions. Rejected pairs receive zero under the strict delivery rule.
No model was shown a truncated note. A rejected response is a resource
failure under this policy, not an observed error by the source model.

At 16 KiB, 13 pairs succeed with both methods, 19 only with ledger,
24 only with ReSum and 115 with neither. Restricting the comparison to
the 85 pairs both methods can deliver gives 32 vs 22 (+11.76 pp).
That restriction drops 86 pairs, including 15 ReSum successes. It answers
a different question from the all-task service guarantee.

### How strong is the negative finding?

The frozen five-point hypothesis is **contradicted** by its own decision
rule. The stratified task-group resampling range is [-11.377, +4.938] pp.
The interval includes zero. The sign of a population effect remains
uncertain and the five-point boundary is close.

Post hoc numerical check, kept separate from the primary decision.
Repeating the algorithm for seeds 20261221 through 20261230 produced
upper endpoints from 4.891 to 5.025 pp. One of ten crosses 5.
To eliminate simulation noise, the verifier also enumerates the exact
bootstrap distribution by convolving integer (net successes, pair count)
frequencies for task groups, preserving domain and group multiplicities.
Its 2.5th and 97.5th percentiles are -700/61 and 900/181 pp
(approximately -11.475 and +4.972). About 2.491% of the resampling
mass reaches +5 pp. This is a conditional resampling fraction, not a
p-value or posterior probability. Exact computation removes Monte Carlo
noise only. Group selection, historical configurations and reader choice
still matter. Neither check replaces the frozen seed or threshold.

## What happened between delivered state and action?

All 171 A/B payloads differ within each method. Byte inequality does
not establish semantic sufficiency. Before applying the cap, separate
the following mutually exclusive L2 outcomes.

| Method and population | Pairs | Same action | Changed, both right | Changed, at least one wrong | Invalid pair |
|---|---:|---:|---:|---:|---:|
| Ledger, all | 171 | 75 | 65 | 28 | 3 |
| ReSum, all | 171 | 113 | 37 | 18 | 3 |
| Ledger, L1 both right | 101 | 39 | 43 | 17 | 2 |
| ReSum, L1 both right | 103 | 63 | 28 | 10 | 2 |

The L1 recovery counts are close. The source action model changes
actions in 93 valid ledger pairs vs 55 summary pairs. Of the changed
pairs, 65/93 and 37/55 succeed respectively. The larger number of
changes includes 10 additional changes without paired success in the
aggregate. L1 and L2 use different tasks and models. The L1-positive
subsets also differ. This cannot isolate internal reasoning, show that
a model read a file, or establish transfer. It provides a useful
contrast to the four invariant local cases while leaving their result
and Qwen3-4B's unresolved qualification untouched.

## Prespecified fallback

For each arm independently, use the ledger decision if the ledger fits,
else the fixed summary decision if that fits. Never look at success or
the opposite arm to route. The replay selects 198 ledger arms and 144
summary arms, with 28 mixed pairs and no abstentions. Both decisions
are correct on 50/171 pairs vs 37/171 with ReSum alone (+7.60 pp).
There are 25 wins and 12 losses relative to ReSum, with 25 joint
successes. The hybrid delivers 3,437,051 state bytes versus 2,141,253
for ReSum alone, about 61% more. It presupposes two existing artifacts
and compatible source predictions. Joint creation and storage costs
are unknown. No new inference or router deployment occurred.

The next fair comparison should include this size-only fallback as a
control when dual artifacts are allowed. Charge both artifacts and
creation calls, enforce equal storage and delivery ceilings, report
coverage on all pairs, and separately show errors after admission.
This applies the CST distinction between representations and delivered
bytes and CIL's paired task-value comparison. The existing cross-family
reader prerequisite remains open.

## Reproduction and evidence boundaries

Source: Oks et al., [DC-Bench](https://arxiv.org/abs/2612.01503),
[public dataset at the locked revision](https://huggingface.co/datasets/dc-bench-memory/dc-bench/tree/52512929c51b722a80d0b452dd6af67c07d3f8c7),
CC BY 4.0. Derived development aggregates only. The upstream study
already evaluates memory folds, token settings and action accuracy.
This analysis joins released state lengths to recorded predictions by
method, domain, pair and arm, with independent gold checks. The result
files do not supply an independently authenticated prompt trace.
No claims about new source inference, novelty, private telemetry or
energy. The 16 KiB cap applies only to UTF-8 state payload bytes.

Python 3.12 standard library. The three existing locks pin 80 files
(245,420,872 bytes). Full-file checks cover all eight domains. Only
the 71 existing development groups contribute to the outcome analysis.
All other 293 groups are excluded from contrasts. Source L1 probe
errors and invalid actions are retained. No changes to earlier archives.

```sh
python -m unittest discover -s tests -p test_dc_delivery_contrast.py -v
python -m experiments.continuity.dc_delivery_contrast /tmp/dc-contrast \
  --download --output /tmp/contrast.json
cmp /tmp/contrast.json archive/evidence/continuity-dc-delivery-development.json
```
