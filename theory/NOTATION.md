# ESI v0.3 — notation and mathematical scope

Review candidate; copyright © 2026 yaqiang.chen, CC BY 4.0. AI-assisted. This convention applies to new consolidated documents and Paper 001 revision; original experiment source identifiers remain reproducible. No universal ESI law is asserted.

| Symbol | Meaning | Units/type |
|---|---|---|
| X_t | reference physical/model state | declared state space |
| U_t | admissible external input | declared input space |
| Omega_t | external conditions | declared |
| Z_t | scoped representation of state or observable history | typed tuple |
| E_t | energy-related projection, not necessarily expenditure | typed, J/W where appropriate |
| U_phys, B_ex, E_cost | internal energy, exergy, measured expenditure | J |
| S_world, S_model | external and internal relational organization | typed |
| S_th | thermodynamic entropy | J/K |
| I_t | encoded information state | declared |
| MI(Y;Z) | mutual information | bits with base-2 log |
| Y | declared prediction target | task-specific |
| P_H | conditional target law at horizon H | probability kernel |
| T_z | abstract state transition kernel (formerly K in some documents) | probability kernel |
| D_TV,H | within-fiber TV diameter | dimensionless |
| R_ell | expected risk for declared loss ell | loss units |
| B_res | declared resource budget vector | componentwise units |
| J_task | performance score, higher is better | declared |
| n_cap(t) | count of validated capabilities in a fixed catalog | count |
| G_cap,L_cap | additions/losses to that catalog | count/step |
| C_T=(A_T,O_T,K_T,V_T) | separate evidence dimensions | evidence records |
| Delta_K | paired benefit of historical evidence | declared task units |
| k_spring | spring stiffness (local k in EXP-006) | N/m |
| n_err | number of wrong votes (local K in EXP-010) | count |
| alpha_gain,delta_loss | exogenous entry acquisition/loss probabilities | per discrete step |

Do not sum heterogeneous resource units or confuse task score J_task with the joule symbol J. H used as a horizon in formulas is distinct from the named ACB governance axis H. Local symbols in legacy experiments are preserved rather than rewriting archived results.

## Continuous and partially observed cases

The finite-state result in RFC-001 is not restricted by the definition of TV to discrete targets. For a declared family of probability kernels P_H(dy|h,u), history h and an observable-history encoder z=phi(h), one can compare the supremum of TV over same-z histories and fixed allowed inputs. Here the target laws must exist, e.g. regular conditional probabilities on standard Borel spaces with a specified version and scope; use essential suprema under an observational distribution where pointwise null histories are not identified. An observational conditional law is not automatically an interventional law. For infinite spaces, measurability of a representative-based abstract kernel is an additional condition; do not automatically extend the finite minimax construction.

For a finite collection of target laws or an admissible measurable approximation, triangle inequality gives D/2 <= r* for the minimax TV radius; an admissible representative gives r* <= D. For continuous dynamics with deterministic point-valued predictions, distinct Dirac laws have TV=1 even if arbitrarily close numerically. This is why EXP-006/007 report physical prediction error and spreads rather than treating TV as a calibrated physical distance.

For fixed action a and loss bounded in [0,L], the difference in expected loss under P,Q is at most L TV(P,Q). If both permit the same decisions, the difference between optimal Bayes risks is bounded by the same value. For a Q-optimal action applied under P the excess P risk is at most 2L TV(P,Q), by adding and subtracting the two risks. These are standard inequalities; use only with bounded loss and comparable decisions.

Unbounded squared loss is different. Consider P=point mass at zero and Q_e=(1-e)P+e point mass at e^{-1} for 0<e<1. TV=e tends to zero, but expected squared loss of the fixed zero prediction under Q_e is 1/e, and the optimal squared-error risk is Var(Q_e)=1/e-1. Thus TV alone controls neither unbounded squared loss nor optimal MSE. Finite second moments for each distribution individually do not imply uniform control. If target and predictions lie in a bounded interval of width D_y, squared loss is bounded by D_y^2. Alternatively, with finite second moments, W_2(P,Q) bounds the difference of root mean square errors for any fixed real prediction a: |sqrt(E_P[(Y-a)^2])-sqrt(E_Q[(Y-a)^2])| <= W_2(P,Q), by Minkowski's inequality over couplings and taking the infimum. These do not establish physical-energy or predictive gains.

For log loss on a discrete alphabet, the regret of reporting Q instead of the true P is KL(P||Q), when finite (base 2 gives bits). Pinsker's inequality with natural logarithms gives TV <= sqrt(KL_nats/2); the reverse direction does not hold without additional restrictions. A Q that assigns zero probability to a positive-P outcome can have infinite log loss even for arbitrarily small TV. Under a fixed observational joint law and unrestricted optimal log-loss predictors, the gain from retaining X rather than its coarsening Z is MI(Y;X|Z); appropriate finiteness conditions are required for entropy subtraction. This is an average statement, not controlled closure.

For nested observable history and its deterministic encoding, finite second moments and unrestricted squared-error predictors, the risk gap is E[(E[Y|h]-E[Y|z])^2]. A restricted model class can introduce extra approximation and estimation error. For partially observed Markov systems, a filtering distribution may be a sufficient statistic under the known model; exact sufficiency and observability are different questions. A learned compressed history needs separate predictive and controlled transition/emission tests. No generic closure is guaranteed.

## Implication for EXP-014

The pilot uses bounded zero-one classification loss and a fixed time-ordered test set. It measures predictive benefit of a specific record policy under a fixed classifier; it does not estimate worst-case TV diameters, interventional kernels, physical observability, or joules. Source layout is a feature grouping, not an intervention on physical structure. Negative transfer is an explicit outcome rather than a failed run. Complete inference under an unknown distortion/drift process remains unverified.

## References / standard results
- RFC-001, RFC-002 and ESI-v0.3.0 in this repository.
- Cover & Thomas, Elements of Information Theory, 2nd ed. (2006), probability divergence and conditional mutual information.
- Villani, Optimal Transport: Old and New (2009), Wasserstein distance. Bibliographic pointers, not a systematic priority review.
