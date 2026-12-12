# RFC-002 — Typed ESI dynamics / 数学形式化
Status: Proposed | P0 | depends on RFC-001

## Variables and physical accounting
E is not a single universal scalar: internal energy U[J], available exergy B[J] relative to reference environment, and boundary flows [W] are distinct. For a fixed closed-to-matter system with heat Qdot entering and work Wdot delivered, dU/dt=Qdot-Wdot. Open matter flows require additional terms. Entropy balance dS_th/dt=Sdot_exchange+sigma, sigma>=0, units J/(K s). Do not infer universal dE/dt<=0. Real power is measured separately from simulated resource units.
S is a typed relational state (vertices, attributes, relations, interaction rules); graph is one possible representation, not a scalar. I is a declared random variable, encoding or distribution; H and mutual information in bits are functionals, not conserved physical quantities. The same physical state can instantiate both S and I. Conditional mutual information I(Y;X|Z) is zero for predictive sufficiency under a specified joint distribution; does not itself guarantee interventional sufficiency.
External environment omega, time, boundary and intervention remain explicit.

## Dynamics
For a finite model z=(e,s,i), with valid state set Z subset E x S x I, specify an externally fixed transition kernel K(z'|z,u,omega). Sum_z' K=1, K>=0. Forecast observables by marginalizing K; declare valid state transitions, units and boundary conditions. Deterministic models are delta kernels. Factorization K=K_E(e'|z,u,omega) K_S(s'|e',z,u,omega) K_I(i'|s',e',z,u,omega) is the chain rule, not evidence for a causal order. Test causal arrows separately with controlled interventions. Do not sum unlike quantities.

## Minimal illustrative finite model
Fixed binary symbol x, noisy readout y=x XOR n (n Bernoulli(p)), and encoding i=y. Static topology s fixes which symbol is read. For equiprobable x, I(x;y)=1-H_b(p) bits. At p=0.1 this equals about 0.531 bits; at p=0.5 it is zero. This is a predictive information model, not proof of universal energy-information coupling. An energy counter e in budget units decremented per read is merely an accounting variable, not thermodynamic energy. A physical device experiment would require measured input power and an explicit system boundary.

## Acceptance / falsifier
Provide typed equations and at least one normalized transition model with a held-out prediction, exact null and dimensional checks. Reject numerical predictions that fail uncertainty bounds. The general unspecified kernel is a modeling language, not an empirical law. New equations require independent measured parameters and comparisons to simpler models.
