# RFC-001 — ESI state sufficiency and minimality / 三元最小完备性
Status: Proposed | P0

## Claim and scope
ESI is a family of descriptive abstractions, not a claim that energy, structure and information are independent substances. Fix system boundary, scale, intervention set U, forecast horizon H and observable Y before selecting features. Let microstate x include all state needed by a reference model; z=pi(x)=(E,S,I). Environment and intervention are explicit, not free hidden variables. Never define I as a lossless copy of the whole microstate merely to win the test.

For a finite controlled Markov model, exact predictive sufficiency at horizon one requires P(Y'|x,u)=P(Y'|pi(x),u). For a closed abstraction over all horizons also require equality of the probabilities of entering each abstract state for every pair x,x' with pi(x)=pi(x') and every allowed u, together with equality of observable emissions. Otherwise retain history or report residual error. This is a testable aggregation condition, not an ontological proof.

Define epsilon_H = sup over paired histories with identical z and allowed interventions of total variation distance between their predictive distributions at horizon H. Exact sufficiency: epsilon_H=0. Approximate sufficiency: epsilon_H <= a preregistered tolerance. Compare held-out predictive loss and calibration for practical estimators; distinguish estimation uncertainty from a proof of sufficiency.

## Minimality
Compare ESI with E,S; E,I; S,I and expanded candidates (matter inventory, geometry, phase/velocity or history). Freeze representational precision, data and model capacity. Test whether removal of each component worsens predictive loss by a meaningful margin; compare complexity costs. Overlap between structure and encoded information is expected. Minimality is task-relative, not uniqueness or universal minimality.

## Exact counterexample
A toy object on a line at position q=0 with velocity v=+1 or -1 has identical kinetic energy, identical static position/structure and identical position reading at t=0. For q'=q+v, the two next positions differ. Under this restricted encoding ESI is insufficient (TV=1). Including momentum/velocity or suitable history in a declared feature makes this toy prediction sufficient; it does not establish universality. A complete structure variable might already encode velocity; the counterexample targets the restricted encoding, not every possible ESI model.

## Acceptance / falsifier
Publish explicit feature dictionary and boundary, one exact counterexample, one positive finite example, and comparison protocol. Reject a specified abstraction if same abstract state yields incompatible outcomes. If a feature can be removed without meaningful loss under adequately powered tests, do not claim its necessity. Never silently redefine variables after failure.

## v0.2.1 — Formal refinement and exact enumeration / 形式化研究

### Three different claims
Ontology (what exists), descriptive representation (what is recorded), and predictive sufficiency (what supports forecasts) are distinct. Adopt the third as the testable target. E, S and I are projections of a physical state, not necessarily independent substances. Statistical dependence does not establish redundancy; redundancy is relative to the target and admissible encoders. Landauer's physical realization argument does not prove a three-element ontology.

### Proposition 1: exact prediction criterion
For finite microstates x, fixed environment, admissible interventions u and specified outcome Y, define D(pi)=max over x,x' with pi(x)=pi(x') and u of TV(P(Y|x,u),P(Y|x',u)). Empty pair comparisons are zero (identical states are permitted). TV(P,Q)=0.5 sum_y |P(y)-Q(y)|. D=0 iff the conditional outcome kernel is constant on every fiber of pi for every u: necessity follows by substitution; sufficiency follows by defining the abstract kernel using any representative. This is a task-specific equivalence, not a new physical law.

For deterministic targets, D is either zero or one. A nonzero D is a counterexample, even if average loss is small. Separately, uniform-prior Bayes zero-one error R(pi)=1-sum_z max_y P(z,y) for fixed u (average over declared actions). For a deterministic target the full-state error is zero; coarsening cannot decrease optimal Bayes error. This follows because the max of summed counts is at most the sum of separate maxima. Under a fixed distribution, the increase in optimal expected log-loss from coarsening is conditional mutual information. Neither average criterion proves worst-case or interventional sufficiency without the relevant scope.

### Proposition 2: controlled closure
For every x,x' sharing z, every u and each destination block b, require sum_{w:pi(w)=b} P(w|x,u) = sum_{w:pi(w)=b} P(w|x',u). This is the strong lumpability condition applied to every controlled kernel. Together with equal observation laws on blocks (or an appropriate joint transition/emission kernel when observations depend on transitions), it yields an abstract Markov chain under fixed open-loop action sequences and policies based on the abstract history, by induction. One-step accuracy for one observable alone is weaker. Time, environmental rules, and the intervention set remain explicit. This does not cover feedback policies that observe omitted microstates.

### Proposition 3: constrained minimality
Let F={E,S,I}. Given a declared target, loss, data precision, and cost budget, define Delta_j=R(F without j)-R(F). All three Delta_j>0 with R(F)=R(full) establish irreducibility under these particular feature deletions, not global minimality. For approximate predictive sufficiency use D<=epsilon and preregistered effect margins. A global minimality claim additionally needs a declared encoder class, feature complexity cost (e.g. log2 of occupied state count, or code length under a fixed prior), and a search or lower-bound proof. For a binary AND target, encoding the output itself needs only one bit for one-step prediction; hence three separately necessary given features need not be a globally minimal representation. Do not permit encoders that use future labels or undeclared target leakage.

### Exact toy examples (not empirical physical measurements)
Run: node experiments/rfc001-exact.mjs

All states and permitted actions are equiprobable. E/S/I are binary feature labels only; no thermodynamic quantities are measured. Each cell below is minimum possible zero-one prediction error. The program enumerates all states, groups identical features and chooses the majority outcome; it also reports the worst-case TV diameter.

| Toy world | Full | ESI | ES | EI | SI |
|---|---:|---:|---:|---:|---:|
| Three independent bits; Y=e AND s AND i | 0 | 0 | 0.125 | 0.125 | 0.125 |
| Redundant bits i=s; Y=e AND s | 0 | 0 | 0 | 0 | 0.25 |
| Hidden bit h; Y=(e AND s AND i) XOR h | 0 | 0.5 | 0.5 | 0.5 | 0.5 |
| Controlled closure; next z=(e XOR u,s XOR e,i XOR s) | 0 | 0 | 0.5 | 0.5 | 0.5 |

The last model contains an extra nuisance bit that does not enter the next-z map; it may be updated independently, so the abstract chain is closed for both u=0 and u=1. All zero-error cells have D=0 and all positive-error cells have D=1 because outcomes are deterministic. The program checks all 16 subset-error/diameter pairs and four full-state errors. It was executed in a JS runtime before publication; no physical or AI experiment was run. The first and last worlds show conditional irreducibility, the second shows redundancy, the third shows insufficiency. They establish no universal privileged number of dimensions.

### Implications and next validation
Reject unconditional three-way sufficiency; retain a scoped family of falsifiable hypotheses. First real-world candidates: passive electrical circuit measurements, a mechanical oscillator with position and momentum, and fixed recorded learning traces. Specify feature dictionary, target, intervention, cost and null model before analysis. Compare physical-state baseline, ESI, each ablation and expanded candidates. Use independent holdouts, uncertainty and measurement error; report negative results. Do not claim metaphysical irreducibility or civilization from these tests.

### Research antecedents
- Landauer (1991), Information is physical: https://physicstoday.aip.org/features/information-is-physical
- Shalizi and Crutchfield (2001), Computational Mechanics: Pattern and Prediction, Structure and Simplicity: https://arxiv.org/abs/cond-mat/9907176
- Kemeny and Snell, Finite Markov Chains, strong lumpability; see also Testing lumpability in Markov chains (2003): https://www.sciencedirect.com/science/article/pii/S0167715203001263

The above propositions restate standard probabilistic ideas in the ESI setting; no priority or novel theorem claim is made.

## v0.2.2 candidate — physical reference model

See [harmonic oscillator study](RFC-001-oscillator.md) for an analytical classical model and executed finite-grid ablations. This is mathematical validation against known dynamics, not empirical measurement or a new ESI law.

## v0.2.3 candidate — dissipation and observability

See [RLC study](RFC-001-rlc.md) for a standard dissipative physical reference model, energy-only closure counterexample, finite-grid ablations, and noise-conditioned two-sample observability. No empirical measurement or universal coupling law is claimed.

## v0.2.4 candidate — model adaptation under changing conditions

See [offline RC identification study](RFC-001-adaptation.md) for exact predictive risks and a bias-variance crossover. Separate model parameter changes from external physical structure changes. No autonomous control or laboratory data.

## v0.2.5 candidate — information structure and predictive efficiency

See [EXP-009](RFC-001-information-efficiency.md) for a scoped Bayesian risk and information-gain comparison across correlated observation structures. Distinguishes hypothetical cost from measured energy; no physical or AI empirical result.
