# ESI v0.3.0 — Scientific consolidation / 理论收敛（review candidate）

**Status:** proposed research framework, not a validated unified natural law. Author: yaqiang.chen (陈亚强), Independent Researcher. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original text licensed under https://creativecommons.org/licenses/by/4.0/ ; prior MIT grants unchanged. AI assistance disclosed. Research baseline v0.2.1 DOI https://doi.org/10.5281/zenodo.25132154 identifies only the earlier archive. This candidate has no release tag, DOI or peer review.

## 1. Central question / 核心问题

Under explicit physical, informational and organizational constraints, what representations are sufficient for predicting a specified system, and what evidence establishes retention and improvement of task-relevant capabilities across time and participant replacement?

在明确物理、信息与组织约束的条件下，哪些系统表征足以支持指定预测？哪些可检验的证据能够说明能力跨时间、跨主体存续或改善？ESI 不假设三元独立本体，不推断宇宙存在朝向文明的目的，不将智能、意识、自主性和文明相互等同。

Distinguish physical law, mathematical consequence under stated assumptions, operational definition, empirical hypothesis, and normative evaluation policy. No new natural law is established. The research contribution sought is a transparent, comparative evidence framework; superiority over existing approaches and global originality are unproven.

## 2. Three methodological commitments / 三项研究承诺

M1 Physical realizability: actual computation and information carriers obey applicable physics. This inherits physical laws, not a new independent axiom. Stored energy, exergy and energy expenditure are not interchangeable.

M2 Scoped representation: define system boundary, variables, observations, interventions, target and time before assessing a representation. Relations and context may change function, but no blanket direction of effect is assumed.

M3 Comparative evidence: measure capability against explicit controls on fixed or anchored tasks, account for resources, distinguish variation from validation and retention, and preserve negative results. This is a methodological requirement, not a law of nature.

## 3. Typed system and state abstraction

Define scope Lambda=(boundary, environment, admissible inputs, observation law, target, horizon, loss, resource accounting). Let X_t be the reference state, U_t externally specified input, Omega_t external conditions; extend the state with relevant history if necessary.

$$
X_{t+1}\sim P(\cdot\mid X_t,U_t,\Omega_t),\quad
Y_t\sim P_Y(\cdot\mid X_t,U_t,\Omega_t),\quad
Z_t=\pi_\Lambda(X_t)=(E_t,S_t,I_t)\in\mathcal Z_\Lambda\subseteq\mathcal E\times\mathcal S\times\mathcal I.
$$
For a partially observed system, use a declared observable history encoder rather than silently equating access to X with physical measurement. I_t is a representation (possibly a vector, symbol or probability distribution); denote mutual information by \mathsf{MI}, thermodynamic entropy by S_th. S_t is a typed relational structure, possibly including higher-order relations, parameter values or physical constraints. S_world and S_model distinguish external organization from internal model parameters. Overlap is allowed; no universal additive or product formula for E,S,I.

For a closed-to-matter system with heat entering and work delivered, dU/dt=Qdot-Wdot (declare convention and account for all boundary transfers). Entropy balance dS_th/dt=Sdot_exchange+sigma, sigma>=0 in applicable thermodynamic descriptions. Internal energy U and exergy B are measured in J; power in W; thermodynamic entropy in J/K. Information measured in bits is not the same quantity as thermodynamic entropy. Define expenditure E_cost in J only for measured, non-overlapping system boundaries; hypothetical resource counters have their own units.

## 4. Three mathematical criteria (inherited from RFC-001)

See [notation and continuous mathematical scope](NOTATION.md) for the canonical symbols, bounded-loss TV guarantees, unbounded-loss counterexample, Wasserstein and log-loss conditions, and observable-history distinction. The finite-state proofs below retain their original assumptions.

For finite reference states and a declared conditional future-target distribution, let
$$
D_H(\pi)=\max_{\pi(x)=\pi(x'),u}\mathrm{TV}(P_H(\cdot\mid x,u),P_H(\cdot\mid x',u)).
$$
The input u denotes a declared admissible input sequence where appropriate. Exact target sufficiency is D_H=0. The minimax total-variation radius r* for approximating kernels by an abstract kernel obeys D_H/2<=r*<=D_H (triangle inequality and representative selection); this is a known metric argument. Average held-out risk cannot alone establish worst-case sufficiency.

Controlled closure for a finite Markov reference requires equality, for all same-block x,x' and allowed u, of transition probabilities into each destination block, together with compatible observation laws. A transition-dependent emission requires the relevant joint law. Closure holds for declared abstract-history policies, not policies observing omitted microstate information. This is strong lumpability, not a new law.

Define R(F) as optimal expected task loss under a fixed prior and predictor class which permits ignoring supplied features; Delta_j=R(F without j)-R(F). If sufficiency and positive deletion gaps hold, the chosen features are deletion-irreducible, not necessarily globally minimal. Practical estimation and complexity budgets must be fixed. A compact target-specific encoder or expanded baseline can outperform the named projections. No target leakage, no post-hoc redefining I as all missing information.

## 5. Seven former principles: decisions

| v0.1 | Decision in v0.3.0 | Evidence boundary |
|---|---|---|
| P1 free energy | inherited physical constraint | no empirical new law, no universal monotonic internal energy |
| P2 structure/function | scoped structural hypothesis | relationships may matter; magnitude and sign task-dependent |
| P3 representation | mathematical criteria + empirical hypothesis | conditional sufficiency and redundancy both possible |
| P4 selection/accumulation | stock-flow identity + longitudinal hypothesis | growth not guaranteed; fixed task inventory |
| P5 bounded agency | operational evidence definition, not a natural law | no inference of intrinsic goals, consciousness or independent existence |
| P6 organization | resource-matched empirical hypothesis | static joint inference may equal centralized baseline |
| P7 open-ended evolution | finite novelty/utility/transmission evidence, not a law | bounded tests cannot establish indefinite open-endedness |

No seven-law discovery claim survives. Retain the original document as history and label old versions appropriately.

## 6. Unified evaluation vocabulary

For task target Y, observations Z, declared loss ell, and fixed predictor class G, use risk R=inf_g E[ell(Y,g(Z))]. With optimal log loss for discrete targets, reduction from extra observations equals conditional mutual information. Squared loss admits the conditional-mean risk decomposition. Both are known results, not cross-task intelligence scales.

Report Pareto comparisons of risk versus independently recorded resource vector (energy, elapsed time, memory, compute). Risk reduction per joule is meaningful only for measured joules, a declared reference and task. Do not compare unlike losses or omit acquisition and maintenance costs.

Define a fixed anchor-task inventory with validation indicators b_j(t). K_count(t)=sum_j b_j(t) and K_count(t+1)=K_count(t)+G_t-L_t, where additions and losses refer to the same catalog. This identity does not predict rates. It must not be applied unchanged to a changing task space. Keep the continuity evidence K distinct from this count. Information preservation does not guarantee reliable decoding or task benefit.

Civilization-like evidence vector C_T=(A,O,K,V): bounded recorded initiative, coordination, continuity across replacement, repeated independently verified novelty and transfer. Each component is a record of evidence and uncertainty, not an interchangeable scalar. No multiplication, scalar threshold or maturity label establishes civilization. Distinguish human-operated institutions, bounded simulations and independently sustained civilization. No claim of consciousness or moral standing.

## 7. Primary empirical questions and rejection rules

H-R: under a preregistered feature class, boundary and measured or explicitly abstract budget, specified ESI encoders improve out-of-sample loss-cost tradeoffs relative to conventional state/observation baselines. Reject the incremental advantage claim if the matched baseline is no worse within the predeclared meaningful margin, or if sufficiency fails. This is a candidate hypothesis, not established.

H-O: in fixed recorded task traces, a declared representation of joint information explains collective outcomes beyond marginal competence and pairwise dependence. Compare held-out predictive errors with a conventional joint-distribution baseline; failure to improve defeats the incremental explanatory claim. No live autonomous coordination is required.

H-K: on externally collected non-executable records, intact inherited evidence supports anchor performance beyond no-history and randomized-history controls at matched declared budgets and model versions. Reject the specific continuity claim if the effect disappears under matched controls or provenance excludes transmission. A centralized same-access baseline tests whether any observed benefit is uniquely organizational.

H-V: in pre-existing records, independent evaluation confirms novelty relative to a declared reference, verified utility and documented later reuse over multiple fixed periods. Reject if artifacts are equivalent on the declared domain, benefits disappear on independent evaluation, or improvements result from hidden external upgrades. This is finite evidence, not a proof of open-endedness.

H-T: any apparent transition must survive continuous alternatives, independent-entry threshold null, reporting-cutoff changes, uncertainty and appropriate system-size controls. Reject physical criticality claims if those controls suffice. No physical phase transition is established.

## 8. Review gate

See the [evidence and prior-art audit](../research/v0.3/EVIDENCE-REVIEW.md), [ACB v0.2 candidate](../benchmark/ACB-v0.2-candidate.md), and [paper revision plan](../publication/paper-001/REVISION-v0.3.md). PR #15 and #16 are now merged into main (b80ceec and d95cb5). The original audit used their pinned heads; the substantive evidence limitations remain. The research program currently consists of analytical examples and counterexamples, not independently replicated empirical findings. Formal review, systematic originality search, actual physical-energy measurement and pilot data remain outstanding. Evaluation is passive and bounded; no deployment authorization or autonomous evolution experiment follows from this text.

