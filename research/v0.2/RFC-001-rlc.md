# RFC-001 / EXP-007 — RLC dissipation, observability and ESI projections

Status: analytical model and executed numerical enumeration, not laboratory data. Candidate v0.2.3. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original theoretical text is licensed under https://creativecommons.org/licenses/by/4.0/ ; code remains MIT. See AI-DISCLOSURE.md.

## 1. Physical model and existing theory

An unforced ideal series RLC circuit has fixed inductance L>0, capacitance C>0 and resistance R>=0. Let v be capacitor voltage and i current, with sign conventions C dv/dt=i, L di/dt=-v-Ri. Stored electromagnetic energy H=(Cv²+Li²)/2 satisfies dH/dt=-Ri². The loss is transfer to heat, not a violation of conservation. Thermal entropy cannot be quantified without a thermal model; under an ideal isothermal heat sink of temperature T the corresponding heat entropy flow is Ri²/T.

Use charge q=Cv and flux linkage phi=Li, x=(q,phi). Then

\[
H_S(x)=q^2/(2C)+\phi^2/(2L),\qquad
\dot x=(J-D)\nabla_x H_S(x)+Bu,
\quad J=\begin{pmatrix}0&1\\-1&0\end{pmatrix},
\quad D=\operatorname{diag}(0,R),\quad B=(0,1)^T.
\]

Here u is a prescribed source voltage, set to zero in the calculation. The balance is dH/dt=-Ri²+ui. This is standard port-Hamiltonian modeling, not a new ESI law. See van der Schaft, *Port-Hamiltonian Modeling for Control* (2020), https://doi.org/10.1146/annurev-control-081219-092250 ; van der Schaft and Maschke, *Port-Hamiltonian systems on graphs* (2013), https://arxiv.org/abs/1107.2006 . Controlled state equivalence also has established antecedents: Givan, Dean and Greig (2003), https://www.sciencedirect.com/science/article/pii/S0004370202003764 .

## 2. Energy alone is not a closed state

With R=L=C=1 in SI units, two initial states (v,i)=(1,0) and (0,1) both store 0.5 J. Their initial derivatives are 0 and -1 W, respectively. At t=1 s their stored energies are 0.359917 and 0.150277 J. Thus equal energy and structure do not imply equal energy trajectories: phase information matters. This falsifies closure of this scalar energy projection for the declared dynamics.

## 3. Predictive sufficiency and ablation

Fixed uniform grid: L=1 H, R in {0,0.5,1} ohm, C in {1,2} F, E in {0.5,2} J, v0 in {-0.25,0.25} V, current sign d in {-1,+1}. Set i0=d sqrt((2E-Cv0²)/L). 48 admissible states; all underdamped. For alpha=R/(2L), beta=sqrt(1/(LC)-alpha²),

\[
v(t)=e^{-\alpha t}[v_0\cos(\beta t)+(i_0/C+\alpha v_0)\sin(\beta t)/\beta].
\]

Analogous current solution is used by the script. Target is voltage at specified time. Group identical observed features and use each group's conditional mean under the uniform finite prior; this gives optimal squared-error risk, not a fitted estimator or held-out test.

A=(E; R,C; v0); B=(E; R,C; v0,d); C=(E; R,C; v0,i0). B reconstructs current exactly on the admissible state set. C has a redundant energy coordinate. All predictors know L and the target time.

| t (s) | A MSE | B MSE | B minus E | B minus S | B minus I | C minus E |
|---:|---:|---:|---:|---:|---:|---:|
| 0.25 | 0.082627 | 0 | 0.008855 | 0.008607 | 0.142361 | 0 |
| 0.5 | 0.281325 | 0 | 0.030157 | 0.030045 | 0.333678 | 0 |
| 1 | 0.750454 | 0 | 0.080553 | 0.085641 | 0.781534 | 0 |
| 2 | 0.855578 | 0 | 0.092591 | 0.102576 | 0.862049 | 0 |

Units V². B is deletion-minimal on this grid at tested times, not globally minimal. A is insufficient and C exhibits redundancy. All state dimensions are declared; the full phase-state baseline is sufficient.

## 4. Dissipation is not logically identical to information loss

For fixed R,L,C, the linear dynamics in (v,i) have matrix A=[[0,1/C],[-1/L,-R/L]]. The finite-time map exp(At) has determinant exp(-Rt/L)>0 for every finite t. It is mathematically invertible in the ideal noiseless model, despite decreasing stored energy when R>0. For a finite discrete initial label X0, fixed structure, exact observation Xt, and known time, injectivity gives H(X0|Xt)=0 and mutual information I(X0;Xt)=H(X0). This does not imply reversal of real thermodynamic dissipation; the environment is omitted and precision is idealized. As t tends to infinity, the stable unforced circuit approaches zero for R>0. Finite precision and measurement noise can erase distinguishability much earlier.

## 5. Information can be distributed across time

With known circuit parameters, take two voltage samples at 0 and delta>0. Write v(delta)=a v0+b i0. Here a=exp(-alpha delta)[cos(beta delta)+alpha sin(beta delta)/beta], b=exp(-alpha delta) sin(beta delta)/(C beta). When b!=0, the two samples reconstruct i0=(v(delta)-a v0)/b. At exceptional sampling intervals beta delta is a multiple of pi and this two-sample map is singular. Known parameters and exact samples are essential.

For independent zero-mean additive voltage errors with equal standard deviation sigma_v, this unbiased reconstruction has current RMSE sigma_v sqrt(1+a²)/|b|. For R=L=C=1, sigma_v=0.01 V:

| delta (s) | current RMSE (A) |
|---:|---:|
| 0.05 | 0.289915 |
| 0.1 | 0.148499 |
| 0.25 | 0.063685 |
| 0.5 | 0.035575 |
| 1 | 0.022455 |
| 2 | 0.024119 |

These are analytical noise-error predictions, not measured errors; no assumed Gaussian distribution is necessary for the second-moment formula. Short intervals can amplify noise, and late samples can lose signal due to damping. This is a simple observability and conditioning example, not a universal optimum sampling theorem.

## 6. ESI coupling: typed physical process plus observation

Separate physical state x, structural parameters S, stored energy E=H_S(x), and informational representation z=f(y_0,...,y_t;S) with measurement law p(y|x,S). These are related but not independent dynamical variables. A physically grounded model consists of a physical transition, energy balance, and observation/estimation law. In this example S is fixed during each trajectory and no informational feedback changes the circuit. If a future model includes a controller, its physical input and information access must be declared explicitly. A causal loop must not be inferred from an observational association.

Candidate ESI hypothesis for future tests: under a fixed task, declared encoder class and noise/resource budgets, an energy-aware structural representation can improve predictive risk or cost relative to matched alternatives. This is not established by the present exact coordinate examples. The null is no improvement over conventional state-space observers. Predeclare measurement precision, target, cost, train/test split and comparison before empirical work.

## 7. Reproduction and boundaries

Run node experiments/rfc001-rlc.mjs. Results are in experiments/rfc001-rlc-results.json. The script was run in a JS runtime. Initial-energy and algebraic balance residuals were checked to 1e-12; the balance residual is a floating-point identity check, not independent validation of real dynamics. All 28 risk checks across four horizons and seven encoders passed. No laboratory instrument, real AI experiment, empirical entropy estimate, or discovery of a universal three-way law is claimed.
