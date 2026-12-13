# RFC-004 / EXP-013 — Stock-flow dynamics and an artificial threshold null model

Status: candidate v0.2.9. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original text licensed under https://creativecommons.org/licenses/by/4.0/ ; code MIT. AI assistance disclosed. This is an offline analytical null model, not a physical or historical theory of civilization.

## 1. Boundary and measurement

Choose a fixed finite catalog of independently defined anchor-task capabilities. Each catalog entry is either present (passes an external fixed validation criterion) or absent. All transition probabilities are imposed by the analyst, not selected by an agent. No autonomous innovation, self-improvement, resource acquisition, real systems, interventions or policies are implemented. The example has no evolving task catalog and no inter-entry coupling. It is intentionally incapable of explaining open-ended growth or endogenous institutional change.

For the count of present entries K_t, define G_t as the count of absent entries that become present, and L_t as the count of present entries that become absent. Then K_(t+1)=K_t+G_t-L_t is an accounting identity, not a predictive law. Costs and physical energy are not observed. The variable x_t is the expected fraction of present entries, not intelligence, civilization or thermodynamic entropy.

## 2. Exogenous two-state Markov reference

Let each absent entry become present with fixed probability a and each present entry become absent with fixed probability d per step. Assume independent entries and independent transitions conditional on current states. The expectation is

\[
x_{t+1}=x_t+a(1-x_t)-d x_t.
\]

For a+d>0, the stationary fraction and exact solution are

\[
x_*=\frac{a}{a+d},\qquad x_t=x_*+(x_0-x_*)(1-a-d)^t.
\]

For 0<a+d<1, the mean approaches x_* monotonically; growth, decline and stationarity depend on x_0 relative to x_*. For a+d=0, the initial state persists. More generally |1-a-d|<1 ensures convergence, which may oscillate if a+d>1. The tested cases are monotone. These are standard elementary Markov-chain results. Identical equilibrium can arise from different rates; equilibrium alone cannot identify turnover or transient speed. No causal mapping from E, S and I to a or d is claimed. Such a mapping would require independent measurements, interventions, and model comparisons.

| case | a | d | initial fraction | stationary fraction | step 5 | step 20 |
|---|---:|---:|---:|---:|---:|---:|
| growth | 0.2 | 0.05 | 0.2 | 0.800 | 0.657617 | 0.798097 |
| decline | 0.05 | 0.2 | 0.8 | 0.200 | 0.342383 | 0.201903 |
| steady | 0.2 | 0.05 | 0.8 | 0.800 | 0.800000 | 0.800000 |
| slow | 0.04 | 0.01 | 0.2 | 0.800 | 0.335731 | 0.584908 |
| fast | 0.4 | 0.1 | 0.2 | 0.800 | 0.781250 | 0.799999 |

## 3. A null model for apparent civilization transitions

In the stationary independent-entry distribution, K_N is binomial with parameters N and p=x_*. The underlying fraction has mean p and variance p(1-p)/N. Define an arbitrary binary benchmark pass as K_N/N>=1/2. Its probability is a binomial tail. Fix d=0.2 and vary the externally given a; p=a/(a+0.2) is smooth for a>=0. As N grows, the pass probability approaches zero for p<1/2 and one for p>1/2 by the law of large numbers. At p=1/2 the limit is 1/2 with a diminishing even-N tie correction. The apparent discontinuity in the pass probability is caused by thresholding a concentrating statistic, not by an interaction-driven collective physical transition.

| a | underlying mean p | pass N=16 | pass N=64 | pass N=256 |
|---:|---:|---:|---:|---:|
| 0.1 | 0.333333 | 0.12650072 | 0.00426550 | 0.00000003 |
| 0.15 | 0.428571 | 0.36912793 | 0.15193164 | 0.01263776 |
| 0.18 | 0.473684 | 0.51388054 | 0.38280554 | 0.21739603 |
| 0.2 | 0.500000 | 0.59819031 | 0.54967338 | 0.52490955 |
| 0.22 | 0.523810 | 0.67084060 | 0.69410242 | 0.79547672 |
| 0.25 | 0.555556 | 0.75854352 | 0.84615732 | 0.96766901 |
| 0.3 | 0.600000 | 0.85773028 | 0.95976193 | 0.99951411 |

Changing the reporting cutoff c shifts the large-N crossover to a=d*c/(1-c), provided that rate is feasible. Thus both a sharp curve and sharpening with size can be reproduced by an independent null. Neither is sufficient evidence of a physical phase transition. Here N counts independently defined capability entries, not AI model parameters or autonomous agents; no empirical scaling data are available. The raw mean remains analytic, and the independent-entry model has no interacting collective criticality.

## 4. Implications for ESI and ACB

Do not use a thresholded ACB score to infer a new physical regime or civilization existence. Keep A,O,K,V as separate evidence dimensions. A decline on anchor tasks does not by itself establish loss of civilization. Report the underlying continuous statistics, uncertainty, cutoff sensitivity, independence and dependence alternatives, and matched controls. A candidate transition hypothesis should survive a smooth null and scoring artifacts, with independently justified order parameter and system-size definition. The present calculation does not claim evidence for such a transition.

The stock identity is not a closed ESI dynamical system: energy expenditure, structure, information validity, task drift, and dependencies are not identified from K alone. The existing EXP-006 through EXP-011 and proposed EXP-012 are separate reference examples with different units, not parameters that can be substituted into a universal evolution equation. Further empirical work should use fixed historical or already collected non-executable records, predeclared tasks and reference classes, no live autonomous systems. A literature originality review, actual energy data and independent peer reproduction remain pending.

## 5. Reproduction

Run node experiments/rfc004-dynamics.mjs. The output JSON includes five trajectories, seven external rate settings, three sample sizes per setting, and 270 explicit checks executed in a JS runtime: 205 closed-form versus iterative means, 63 normalization/mean/variance checks of binomial distributions, and two comparison checks. Floating-point tolerances are 1e-12 or 1e-10. This is finite numerical evaluation of known probability laws, not Monte Carlo or observed civilization trajectories.
