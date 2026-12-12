# RFC-001 / EXP-006 — Harmonic oscillator state abstraction

Status: analytical reference model with executed finite-grid enumeration; not an empirical physical experiment. This is the next RFC-001 investigation after v0.2.1. No universal ontology is assumed.

Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original theoretical text is licensed under https://creativecommons.org/licenses/by/4.0/ . Code and prior MIT material retain MIT. AI assistance disclosed in the repository.

## Question

Can separately defined energy, structure and information projections predict an independently specified physical dynamical system? Does the answer depend on the encoder? The physical example is a mass on an ideal linear spring without damping or external forcing. This is an elementary classical model, not new physics.

## Model and scope

Let m=1 kg, stiffness k in N/m, position q in m and momentum p in kg m/s. Energy E in joules and phase-space evolution are

\[
E=\frac{p^2}{2m}+\frac{kq^2}{2},\quad
\dot q=p/m,\quad \dot p=-kq,\quad
\omega=\sqrt{k/m}.
\]

At time t the position is

\[
q(t)=q_0\cos(\omega t)+\frac{p_0}{m\omega}\sin(\omega t).
\]

The target is q(t), with known elapsed time. The model class and fixed m are given to every predictor. There is no measurement noise, damping or intervention. Each system's k is constant, but k varies across the reference ensemble. This ensemble therefore includes multiple declared structures. No causal claim about a universal ESI coupling follows.

## Three encoders

| Encoder | E | S | I |
|---|---|---|---|
| A | energy | stiffness k | signed position q |
| B | energy | stiffness k | position q and momentum sign d |
| C | energy | stiffness k | position q and full momentum p |

A cannot distinguish p and -p when p is nonzero. At q=0, k=1, E=0.5, p=+1 or -1, at t=pi/2 the two predictions are +1 and -1 m: TV diameter 1 for the deterministic outcome distribution. The optimal mean-square predictor on these two equally likely states has MSE 1 m².

B reconstructs p=d sqrt(2m(E-kq²/2)); take d=0 at zero momentum. On physically admissible states it is sufficient for the full ideal trajectory, and the abstract state is closed under this fixed physical model. Encoding sign is not a new independent physical degree of freedom beyond phase space. C is sufficient but its energy coordinate can be computed from k,q,p and fixed m: E is redundant for the target.

## Finite-grid evaluation

Uniform ensemble: E in {0.5,2} J, k in {1,4} N/m, q in {-0.25,0.25} m, sign d in {-1,+1}; reconstruct p, giving 16 valid states. Predict at t=0.25,0.5,1 s. Each model uses exactly the same states and target. For each identical feature tuple, the optimal mean-square prediction is the conditional mean of the exact analytical target on the finite uniform prior. Report MSE in m², and maximum within-group position spread in m. This is a retrospective exact finite-prior risk calculation, not a fitted model or held-out empirical generalization test.

| t (s) | A MSE | B MSE | B without E | B without S | B without I | C without E |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.139243 | 0 | 0.016130 | 0.000347 | 0.192648 | 0 |
| 0.5 | 0.479274 | 0 | 0.055017 | 0.005355 | 0.512464 | 0 |
| 1 | 1.095508 | 0 | 0.120984 | 0.114328 | 1.110043 | 0 |

A is insufficient on all tested horizons. B is sufficient and deletion-minimal on this chosen finite grid for position prediction at all three horizons. C is sufficient and E is redundant. The full phase-space baseline (k,q,p) achieves zero risk. B is an alternative coordinate description, not a compression theorem. Fixed k would remove the predictive need to observe k in this experiment; some horizons or priors can also change deletion results. Across the sampled states B reconstructs all 16 states, so its exact sufficiency on this grid does not demonstrate dimension reduction.

## Reproduction

Run node experiments/rfc001-oscillator.mjs. The implementation enumerates the grid using the analytical solution and reports grouped risk and maximum spread. Checks were executed in JavaScript; maximum initial energy consistency residual is about 5.55e-17 J in double precision. The output is also stored in rfc001-oscillator-results.json. No experimental instrument or measured data is used.

## Implications

The energy coordinate may be predictively indispensable when replacing full momentum with its sign, yet redundant when full momentum is represented. Thus deletion-minimality depends on the feature map and prior, not merely the number of named categories. Energy, structure and information need not be independent substances. The project should distinguish explanatory roles, physical realizability and statistical predictive sufficiency.

Next step: specify a measurement protocol for an actual oscillator (mass, stiffness calibration, position sampling, uncertainty and damping model), compare predictions on independent trajectories, and test whether the ideal abstraction survives noise and model misspecification. That measurement is not completed here.
