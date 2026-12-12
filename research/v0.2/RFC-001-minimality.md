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
