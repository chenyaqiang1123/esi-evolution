# RFC-003 / EXP-010 — Collective predictive evidence: redundancy, complementarity and aggregation

Status: candidate v0.2.6, finite mathematical probability models. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original text licensed under https://creativecommons.org/licenses/by/4.0/ ; code MIT. AI assistance disclosed. No real multi-agent system or civilization has been tested.

## Scope and related work
Extend RFC-001 information efficiency to the O dimension of RFC-003/ACB. Compare static binary predictors and fixed aggregation rules on synthetic probability tables. No live agents, learning loops, resource acquisition, autonomous coordination, or replication. The word collective refers here to a fixed set of observations/predictions, not a society. The models build on standard ensemble classification and information theory, not novel laws. Hong and Page (2004), https://doi.org/10.1073/pnas.0403723101, study functional diversity under specific assumptions; their model omits communication and learning. Kuncheva and Whitaker (2003), https://mlanthology.org/mlj/2003/kuncheva2003mlj-measures/, compare diversity measures and ensemble accuracy. Williams and Beer (2010), https://arxiv.org/abs/1004.2515, distinguish multivariate redundancy and synergy.

## 1. Three-vote error model
Let binary target Y be uniform. Three fixed predictors produce votes Y XOR e_j, where error vector e is independent of Y and each marginal error probability p=1/4. The fixed majority rule fails when K=sum e_j >=2. In the independent case the risk is 3p²-2p³=5/32. In a mixture distribution, with probability rho the three errors are identical copies of one Bernoulli(p) draw, and otherwise independent Bernoulli(p) draws. Pairwise error correlation is exactly rho, and majority risk is

\[
R_{\rm maj}(\rho)=\rho p+(1-\rho)(3p^2-2p^3).
\]

This formula holds for this particular joint law, not all correlated predictors. Give each configuration identical hypothetical three-vote cost and identical aggregation cost. No measured power or latency is claimed.

| rho | individual error | majority error | majority accuracy |
|---:|---:|---:|---:|
| 0 | 0.25 | 0.156250 | 0.843750 |
| 0.25 | 0.25 | 0.179688 | 0.820313 |
| 0.5 | 0.25 | 0.203125 | 0.796875 |
| 0.75 | 0.25 | 0.226563 | 0.773438 |
| 1 | 0.25 | 0.250000 | 0.750000 |

## 2. Pairwise independence is insufficient
For an exchangeable error law, define t=P(K=3). Set P(K=0)=7/16-t, P(K=1)=3/8+3t, P(K=2)=3/16-3t, P(K=3)=t. For 0<=t<=1/16 these are valid probabilities; assign them uniformly to the patterns having each K. Every marginal is Bernoulli(1/4), every pair has joint error probability 1/16, and every pairwise correlation is zero. Nevertheless

\[
R_{\rm maj}=3/16-2t.
\]

More generally the indicator of majority error equals e1 e2 + e1 e3 + e2 e3 - 2 e1 e2 e3. Its expectation explicitly depends on a third-order joint moment.

| t | marginal accuracy | pair correlation | majority accuracy |
|---:|---:|---:|---:|
| 0 | 0.75 | 0 | 0.812500 |
| 0.015625 | 0.75 | 0 | 0.843750 |
| 0.0625 | 0.75 | 0 | 0.937500 |

The middle case is fully independent. The extremes exhibit 81.25% and 93.75% accuracy despite identical marginal and pair statistics. More diversity is not universally better; the complete error law and aggregation rule matter. This is a constructed mathematical counterexample to sufficiency of pairwise descriptors, not a measurement of actual AI error dependencies.

## 3. Complementarity and message sufficiency
Let A,B be independent uniform bits and Y=A XOR B. A fixed observer of A or B alone has optimal zero-one risk 1/2; a fixed joint decoder observing both has risk 0. I(Y;A)=I(Y;B)=0, I(Y;A,B)=1 bit. This elementary example of joint information is familiar in multivariate information theory. If both observers send only their individually optimal predictive probabilities (both 1/2), a decoder receiving those constant messages has risk 1/2. The distinction is between locally sufficient messages for each observer's own forecast and messages sufficient for joint inference. The joint decoder is specified externally and does not learn or emerge spontaneously. A single system with both observations can achieve the same performance. It is not evidence of irreducibly distributed intelligence.

## 4. Resource-adjusted comparison
For a fixed task, budget B and reference class D_base, define R_base(B)=inf over admissible baseline designs with cost<=B of their risk; define R_group(B) similarly for the declared collective class. Candidate organization advantage Delta_O(B)=R_base(B)-R_group(B). Class definitions, information access, resource accounting and aggregation must be fixed in advance. Compare single-system, independent ensemble and same-cost alternatives. If a single predictor can reproduce the same joint decoder under the same budget, this alone is not evidence of organization advantage. No actual baseline frontier is estimated here.

For illustration only, a single 75%-accurate vote costs 1 synthetic unit; three independent votes plus fixed aggregation cost 3.5. Unpenalized risk falls by 3/32. In a risk+lambda*cost comparison, the group wins only for lambda<0.0375, ties at equality. This is an unequal-cost decision comparison, not an equal-budget result. Under the identical 3.5-unit group budget in the specified mixture family, independent votes beat perfectly correlated votes. No resource cost is expressed in joules.

## 5. Implication for ESI
Propose R=F(P(Y,Z1,...,Zn),g,C) as a task-relative risk description with joint distribution, fixed decoder g and declared cost C. Marginal capability, pairwise dependence and group size are not generally sufficient to predict collective performance. The observation/message map is a representation in the RFC-001 sense. Test whether the particular representation preserves joint task-relevant information rather than treating information quantity as capability. Organizational gain remains distinct from persistent coordination, knowledge continuity and cumulative evolution. EXP-010 only studies static aggregation and does not establish any civilization threshold.

Future falsification: in fixed, independently labeled prediction records, compare a declared single-model and same-budget ensemble baseline, jointly available evidence versus fixed compressed messages, and inspect higher-order error frequencies. Preregister task, costs, decoder, and statistical uncertainty. Negative findings are valid. No live autonomous systems are needed.

## Reproduction
Run node experiments/rfc003-collective-evidence.mjs. Exact enumeration over 8 error patterns per distribution and 4 XOR input states; 23 explicit comparison checks passed in JS runtime, with normalization checks in addition. Raw outputs: experiments/rfc003-collective-evidence-results.json. No real energy, AI accuracy or communication overhead was measured. The novelty of this ESI synthesis remains unestablished.
