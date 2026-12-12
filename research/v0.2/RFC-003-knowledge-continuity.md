# RFC-003 / EXP-011 — Knowledge continuity across replacement

Status: candidate v0.2.7; offline finite probability model, not a measurement of AI civilization. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original text licensed under https://creativecommons.org/licenses/by/4.0/ ; code MIT. AI assistance disclosed in repository.

## 1. Scope and antecedents

Extend EXP-010 from simultaneous aggregation to archival continuity across externally specified replacement stages. Cumulative cultural evolution research already distinguishes innovation, transmission, improvement and repetition: Mesoudi & Thornton (2018), https://pmc.ncbi.nlm.nih.gov/articles/PMC6015846/ . Lewis & Laland (2012) model transmission fidelity and loss in cultural accumulation: https://pmc.ncbi.nlm.nih.gov/articles/PMC3385684/ . Caldwell et al., Experimental assessment of capacities for cumulative culture: review and evaluation of methods, https://pmc.ncbi.nlm.nih.gov/articles/PMC6916575/ . This finite statistical example is not a model of human cultural innovation, or a new universal law.

## 2. Reference distribution

A stationary target Y is a uniformly random bit. Each externally numbered stage supplies one independent conditional observation, correct with probability 1-p, p=1/4. The original observations are independent given Y. At each interstage transfer a record survives with probability q; a surviving bit flips with probability r, independently of all observations, target and other transfer events. An erased record never returns. Each record is labeled with its externally specified age a. All decoders and probability tables are fixed in advance. There are no live agents, autonomous memory updates, executable records, or actions in the environment. Replacement is represented by independent fixed prediction evaluations with no hidden state from previous evaluations.

At stage g, record ages are a=0,...,g-1. The survival probability is q^a (age zero always available); the conditional error probability is

\[
p_a=\tfrac12-(\tfrac12-p)(1-2r)^a .
\]

The expected record count M_g=sum_{a=0}^{g-1} q^a equals (1-q^g)/(1-q) for q<1 and g for q=1. This counts available records, not useful information. If q<1 it approaches 1/(1-q), irrespective of fidelity.

For a single age-a record Z_a (including erasure), mutual information with the fixed target is q^a[1-h_2(p_a)] bits, where h_2 is binary entropy. Independent erasure carries no target information. For conditionally independent records given Y, joint information is no greater than the sum of the individual mutual informations, and no greater than H(Y)=1 bit. Counting repeated records as independent information without this cap would overstate their value. The marginal information expression follows from the binary symmetric channel plus independent erasure; it is not an empirical cultural retention law.

## 3. Evaluation and control

Compare two externally fixed decision rules: equal voting over available bits with fair tie breaking, and the Bayes-optimal classifier under the known noise law. The latter serves as an ideal reference that is given the true q,r,p, not an implemented learning method that estimates them. Its finite risk is evaluated directly as 0.5 sum_z min(P(z|Y=0),P(z|Y=1)), with a separate equivalent conditional-error computation and checks for normalization. The no-history control observes only the current bit, giving risk p. The intact-history condition matches a single centralized observer of all original data; it does not prove a collective or civilizational advantage over centralized computation.

Define continuity effect D_K(g)=p-R_g in absolute probability units. Define record retention M_g/g and report actual risk as well as D_K. The same one new observation per stage is supplied across all conditions. Storage and transfer costs are not matched or measured; no claim of equal-total-resource advantage is made. No physical energy measurement or actual model output is used.

## 4. Results

Exact finite enumeration of erased/correct/incorrect observations for six conditions and five odd-numbered stages. The numerical outputs use double precision. The table gives stage-nine risk and expected surviving records.

| condition | q | r | expected records | optimal risk | equal-vote risk | optimal continuity gain |
|---|---:|---:|---:|---:|---:|---:|
| reset | 0 | 0 | 1.000000 | 0.250000 | 0.250000 | 0.000000 |
| perfect | 1 | 0 | 9.000000 | 0.048927 | 0.048927 | 0.201073 |
| erasure | 0.7 | 0 | 3.198821 | 0.175418 | 0.175418 | 0.074582 |
| distortion | 1 | 0.1 | 9.000000 | 0.188975 | 0.223554 | 0.061025 |
| both | 0.7 | 0.1 | 3.198821 | 0.229718 | 0.253797 | 0.020282 |
| randomized | 1 | 0.5 | 9.000000 | 0.250000 | 0.431641 | 0.000000 |

When r=0.5 and q=1, every old record is independent of Y. All records remain present but no additional target information is retained. The optimal risk equals reset risk, while equal voting raises risk to about 0.431641 at stage nine. With both erasure and distortion, equal voting can also be worse than reset. Optimal Bayes risk cannot be worse than reset because an optimal decoder can disregard history. This is not a guarantee for a learned or misspecified decoder.

Perfect transfer reduces risk from .25 at stage one to about .048927 at stage nine, but this is accumulation of evidence about one fixed bit, not innovation or open-ended cumulative cultural evolution. Information about the target is bounded by one bit. The apparent gain depends on stationarity, conditional independence and the assumed availability and noise laws.

## 5. ESI-ACB-K interpretation

Distinguish persistence of records, accuracy of records, independent evidence of usable capability, and genuine cumulative innovation. The current study evaluates only a narrow capability-continuity proxy under externally fixed conditions. It cannot certify K for a real AI system. Future research may evaluate fixed, already collected non-executable records with an independently labeled anchor task, no-history and randomized-history controls, a centralized same-access baseline, equal declared resource budgets and uncertainty estimates. No real population or autonomous improvement experiment is required. Do not treat positive transfer on a stationary task as a sufficient condition for civilization.

## 6. Reproduction

Run node experiments/rfc003-knowledge-continuity.mjs. Outputs in experiments/rfc003-knowledge-continuity-results.json. 135 explicit checks executed in JS runtime: normalization, likelihood-minimum versus conditional-risk agreement, optimal risk bounds, no-information controls and intact-history binomial risk comparison. Tolerance 1e-10 for comparisons; tiny likelihood differences within 1e-15 treated as ties in conditional check. No statistical confidence intervals are applicable to the enumerated model. Independent reproduction, real data and novelty review remain pending.
