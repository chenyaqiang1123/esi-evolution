# RFC-001 / EXP-009 — Information structure and predictive efficiency

Status: candidate v0.2.5; exact analytical comparison and executed numerical checks, not physical energy measurement or empirical AI evaluation. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original theoretical text licensed under https://creativecommons.org/licenses/by/4.0/ ; source code MIT. See AI-DISCLOSURE.md.

## 1. Scope and prior work

Extend EXP-008 from knowledge selection under drift to the value of information under a fixed task and budget. This is a passive comparison of prespecified observation distributions and estimators. No autonomous controller, resource acquisition, live agent population, or self-modification is implemented. Bayesian decision theory and experimental design already study value of information and expected information gain. See D. V. Lindley (1956), On a Measure of the Information Provided by an Experiment, https://doi.org/10.1214/aoms/1177728069 ; Optimal experimental design: formulations and computations (2024), https://doi.org/10.1017/S0962492924000023 . The proposed ESI contribution is a common measurement protocol connecting predictive gain, declared information structure, and separately accounted physical resource costs; originality beyond existing theory remains to be established.

## 2. Task-relative information value

For a fixed joint law of target Y and observations Z, declared loss ell, and action class, define optimal risk R(Z)=inf_g E[ell(Y,g(Z))]. If Z' contains Z and additional observations, the unrestricted optimal risk cannot increase: a decision function can ignore the extra data. This is a statement about Bayes-optimal prediction, not a guarantee for finite training, misspecification, distribution shift, or constrained compute. Under squared error and finite second moments the optimal predictor is E[Y|Z]; R(Z)-R(Z')=E[(E[Y|Z']-E[Y|Z])²] when the information sets are nested. This follows from the orthogonality of conditional expectation.

For discrete targets and base-2 logarithmic loss the optimal risk is H(Y|Z), and the value of added observation W is R(Z)-R(Z,W)=I(Y;W|Z) bits. For continuous densities use differential entropy only when the relevant quantities are finite; mutual information remains a KL divergence. This identity does not equate Shannon information with thermodynamic entropy, or all knowledge with intelligence.

Define prospective efficiency metrics at a fixed task, reference risk, boundary, and operating distribution:

\[
\eta_Q=(R_0-R_1)/C_{\rm total},\qquad
\eta_I=I(Y;Z)/C_{\rm total}.
\]

C_total>0 is a declared cost; only when it is independently measured in joules may the ratios be reported as risk reduction/J and bit/J. Measure acquisition, computation, storage, communication and setup or reset costs under a non-overlapping boundary and declared horizon; report absolute and baseline-relative energy separately. Avoid double counting components. A synthetic cost unit is not a joule. Average efficiency alone is not a reliable comparison when achieved accuracy differs. Report the risk-cost Pareto frontier, target risk, total improvement, and cost; no universal scalar intelligence ranking is proposed.

## 3. Gaussian observation reference model

Let an abstract dimensionless scalar Y have prior N(0,1). Observations Z_j=Y+epsilon_j. The noise is independent of Y, jointly Gaussian, with unit marginal variance and equal pairwise correlation rho in [0,1]. A common-mode realization is epsilon_j=sqrt(rho) U+sqrt(1-rho) V_j, with independent standard normals. The observation covariance is Sigma=(1-rho)Id+rho 11^T. This is a statistical sensor model, not a measured circuit or an RC decay coefficient (the Gaussian prior has unbounded support). Each observation costs one hypothetical budget unit. Changing rho at the same unit cost is an experimental assumption, not a claim that physical sensors have equal energy cost.

For n>=1, the sample mean has noise variance rho+(1-rho)/n. It is sufficient for Y in this Gaussian location model; residual contrasts carry no additional information about Y. At rho=1, all observations coincide. Define effective count n_eff=n/[1+(n-1)rho]. The posterior variance (optimal expected squared-error risk), mutual information, and budget are

\[
R_n=\frac{1}{1+n_{\rm eff}},\quad
I(Y;Z_{1:n})=\frac12\log_2(1+n_{\rm eff}),\quad C=n.
\]

The prior risk is 1, and risk reduction is 1-R_n. The same observation count and per-observation noise variance can yield very different gains because the joint noise structure changes. The correlation is conditional on the latent target; it is not the unconditional correlation between observed signals.

## 4. Executed checks and results

Evaluate n={1,2,4,8,16,32,64}, rho={0,0.25,0.75,1}. Verify each of 28 posterior risks against a separate linear-system calculation of 1/(1+1^T Sigma^-1 1) for rho<1, and the single-observation reduction for rho=1. Checks pass within 1e-10 in JS double precision. The bit values follow analytically from the posterior variance; no independent empirical verification or Monte Carlo uncertainty claim.

| rho | n=16 effective count | risk | bits | bits / cost unit |
|---:|---:|---:|---:|---:|
| 0 | 16.000000 | 0.058824 | 2.043731 | 0.127733 |
| 0.25 | 3.368421 | 0.228916 | 1.063556 | 0.066472 |
| 0.75 | 1.306122 | 0.433628 | 0.602735 | 0.037671 |
| 1 | 1.000000 | 0.500000 | 0.500000 | 0.031250 |

At rho>0, the limiting risk as n tends to infinity is rho/(1+rho); at rho=0 it is zero. A target risk <=0.1 can be reached with 9 independent observations; none of the other three specified correlation regimes can meet it even as n increases without bound. This is a model-specific floor, not a universal bound on intelligence. The maximum average risk gain per unit in the tested grid occurs at n=1, which fails the target risk of 0.1. Therefore a ratio alone can prefer an inadequate design.

A concrete ESI hypothesis for later testing: for a declared task and equal measured physical-energy budget, reducing common-mode observational redundancy may shift the attainable risk-energy frontier. It may fail if more diverse sensors consume greater energy, introduce bias, or provide task-irrelevant data. Compare resource-matched baselines, record joint noise structure, and report uncertainty and null results. Do not infer a general law of increasing intelligence from these equations.

## 5. Reproduction and next stage

Run node experiments/rfc001-information-efficiency.mjs. See experiments/rfc001-information-efficiency-results.json for the 28 configurations, risk, information gain, hypothetical costs and risk floors. Calculated results are analytic model outputs, not physical or AI benchmark measurements. Next validation should use a predeclared passive measurement protocol: independently calibrate the acquisition and computation energy boundary; use a known signal with replicated common-mode and independent measurement errors; fit noise parameters on calibration records; evaluate risk on separate held-out records; compare absolute energy and risk frontiers under the same target. No physical measurements are reported in this release.
