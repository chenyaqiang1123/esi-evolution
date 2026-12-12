# RFC-001 / EXP-008 — Learning a physical model under changing conditions

Status: analytical finite offline study, v0.2.4 candidate. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original theoretical text licensed under https://creativecommons.org/licenses/by/4.0/ ; code MIT. No laboratory measurements, live adaptive controller, autonomous agent, or new natural law.

## 1. Separate physical and representational structure

Distinguish external physical structure S_w (components and parameters), internal representational structure S_m=(M,theta) (fixed model family M and fitted parameter theta), physical state x, and observations y. Changing theta is not a topological change in M, and does not itself alter the external circuit. An external experimenter specifies every physical change and data batch; this experiment is a passive calculation with fixed estimators.

## 2. RC reference system

An ideal resistor-capacitor discharge follows C dv/dt=-v/R, with fixed R,C>0 within a trial. For C=1 F, initial v0=1 V and sample time T=1 s, v(T)=a v0, a=exp(-T/(RC)). Stored energy H=Cv²/2, and dH/dt=-v²/R. The normalized measurement y=v(T)/v0+epsilon is dimensionless. The measurement error is independently +sigma or -sigma with equal probability. Every trial starts at the same voltage; the external reset energy and measurement/computation costs are not accounted for by the discharge equation.

Two batches of n=8 independent synthetic trials have externally fixed coefficients a and b. All estimators have the same available 16 records, but use different fixed subsets/weights. The final target is the noise-free normalized voltage b of phase two. Estimators are sample mean of first batch (frozen), mean of both batches (pooled), mean of second batch (recent), and an oracle supplied the true b (not a fair trainable competitor). The recent window is specified by the experimenter, not discovered automatically. All estimated coefficients lie in (0,1) in these examples. An equivalent inferred resistor is -T/(C log theta).

## 3. Exact predictive risk

For delta=b-a and independent zero-mean noise of variance sigma², squared prediction risks are

\[
R_f=\delta^2+\sigma^2/n,\qquad
R_p=\delta^2/4+\sigma^2/(2n),\qquad
R_r=\sigma^2/n.
\]

This follows from squared bias plus variance. The recent estimator outperforms the pooled estimator exactly when

\[
|\delta|>\sqrt{2}\sigma/\sqrt n.
\]

This is a risk crossover for two prespecified estimators, not a physical phase transition, an automatic drift detector, or a general law of learning. For a weighted estimate with old-batch weight w in [0,1], risk is w² delta²+(sigma²/n)(w²+(1-w)²). The oracle optimal weight is (sigma²/n)/(delta²+2sigma²/n); its dependence on unknown delta prevents treating it as an implemented adaptive method.

## 4. Executed enumeration

Enumerate the two independent binomial counts of positive noise samples, 9 x 9 = 81 weighted outcomes per scenario; this exactly aggregates all 2^16 equally probable sign sequences per scenario. Floating-point arithmetic is used. sigma=0.1, n=8, crossover=0.05.

| scenario | a | b | frozen MSE | pooled MSE | recent MSE |
|---|---:|---:|---:|---:|---:|
| stationary | 0.8 | 0.8 | 0.001250 | 0.000625 | 0.001250 |
| small_shift | 0.8 | 0.78 | 0.001650 | 0.000725 | 0.001250 |
| large_shift | 0.8 | 0.4 | 0.161250 | 0.040625 | 0.001250 |

The same records predict stored energy via Hhat=0.5 theta² J. The target is H2=0.5 b² J. This is derived predictive risk, not measured or consumed learning energy.

| scenario | H2 (J) | frozen energy MSE (J²) | pooled energy MSE | recent energy MSE |
|---|---:|---:|---:|---:|
| stationary | 0.3200 | 0.000801074 | 0.000400281 | 0.000801074 |
| small_shift | 0.3042 | 0.001070464 | 0.000456872 | 0.000761574 |
| large_shift | 0.0800 | 0.058701074 | 0.010287781 | 0.000201074 |

The pooled estimator wins under stationarity and the chosen small shift; recent data win under the large shift. No blanket claim that forgetting or updating always helps is warranted. Comparing only an old frozen estimator would hide the advantage of pooling in stable conditions.

## 5. Typed ESI coupling

A physically grounded description distinguishes external physical state dynamics x'=F(x;S_w,u), physical energy E=H(x;S_w), observations y~p(y|x,S_w), internal representation z=encode(y history), and offline model fit theta'=G(theta,z) under a declared loss. The external R change here is prescribed, not a consequence of the fitted model. No action feedback into the circuit is implemented. A future energy-aware hypothesis must separately measure the cost of acquiring data, computing the estimate, storing it, and applying any authorized physical intervention. This study does not infer learning energy from the capacitor's discharge.

Proposed scoped hypothesis: retaining earlier observations is beneficial only relative to a specified task, distribution and resource budget. The current toy example supports a narrow bias-variance trade-off, already known in statistics. It does not establish a new ESI principle or a general link between memory, biological evolution and civilization. Future tests should compare standard system-identification estimators on independently measured RC trajectories, use preregistered costs and report negative results.

## 6. Reproduction and antecedents

Run node experiments/rfc001-adaptation.mjs. Results include all probability sums and 12 risk/formula comparisons (including oracle), checked within 1e-12. The noise sequences are enumerated rather than sampled. No confidence interval or empirical generalization claim is appropriate.

Related established methods: Lennart Ljung, System Identification: Theory for the User, 2nd ed. (1999), https://www.informit.com/store/system-identification-theory-for-the-user-9780136566953 ; Gama et al. (2014), A Survey on Concept Drift Adaptation, https://repositorio.inesctec.pt/items/fa4e59eb-b0cf-44f0-994a-c6634999d435 . ESI's contribution here is a scoped comparison and separation of physical state, model parameters and information, not invention of system identification or bias-variance theory.
