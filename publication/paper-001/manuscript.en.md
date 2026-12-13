# From Energy to Civilization: An Energy–Structure–Information Framework for the Emergence and Evolution of Intelligent Systems

**HISTORICAL WORKING DRAFT — framework superseded by the [v0.3.0 theory candidate](../../theory/ESI-v0.3.0.md). This manuscript has not yet been revised and must not be cited as current theory.**

**ESI Research Paper 001 — working manuscript v0.1**

Proposed author: yaqiang.chen (陈亚强), Independent Researcher  
ORCID: https://orcid.org/0009-0006-0563-2623  
Correspondence: chenyaqiang1985@gmail.com  
Research baseline: ESI v0.2.1, https://doi.org/10.5281/zenodo.25132154  
Repository: https://github.com/chenyaqiang1123/esi-evolution

Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. Original new manuscript text licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Previously MIT-licensed material retains its original permissions. Third-party works remain subject to their own rights. Working draft for human review, not submitted to a journal, not peer reviewed. The DOI identifies the earlier framework archive, not this manuscript.

## Abstract

Thermodynamics, information theory, complex systems science and evolutionary theory provide complementary descriptions of physical constraints, organization, representation and adaptation. We propose the Energy–Structure–Information (ESI) framework as a research vocabulary for relating these descriptions to intelligent systems and the emergence of civilization-like collective capabilities. ESI treats energy, structure and information as candidate projections of system state, rather than independent ontological substances. Its central methodological contribution is a scoped application of predictive sufficiency, feature-deletion minimality and controlled state aggregation. Exact finite-state enumeration demonstrates four possibilities: conditional irreducibility, redundant features, hidden-variable insufficiency and closed abstract dynamics. These results refute unrestricted sufficiency for arbitrary preassigned ESI encoders, but establish neither universal irreducibility nor a privileged number of fundamental physical variables. We further propose an operational evidence vector for agency, organization, knowledge continuity and cumulative evolution, alongside an artificial civilization benchmark protocol. The present work is a framework and a mathematical demonstration, not an empirical validation of civilization emergence or a new law of nature. We specify competing hypotheses, controls, failure conditions and research priorities.

**Keywords:** predictive sufficiency; state abstraction; thermodynamics; information theory; complex systems; cumulative evolution; artificial intelligence; civilization-like capabilities

## 1. Introduction

Living systems and computing systems operate within physical constraints. Both can contain persistent structures that encode distinctions relevant to future behavior. Neither observation establishes that their mechanisms, objectives or modes of evolution are identical. A useful cross-domain framework must make explicit what is preserved by an abstraction, what is omitted and how failure can be detected.

The problem is twofold. First, can a small set of interpretable state projections predict the future behavior of a specified system without preserving every microscopic detail? Second, what evidence distinguishes intelligent individual behavior from collective capabilities that persist across changes in participants and accumulate validated innovations?

ESI addresses these questions at different logical levels. The physical laws constrain possible implementations. The state representation describes a model. The transition kernel describes dynamics. The evaluation protocol makes limited behavioral claims testable. None of these layers is interchangeable with the others.

This paper contributes: (1) a disciplined ESI representation vocabulary; (2) three mathematical criteria connecting it to established probabilistic ideas; (3) reproducible finite examples and counterexamples; and (4) a prospective evidence framework for civilization-like collective behavior. The claimed contribution is the integration and application of these ideas; priority and global originality remain to be established by a systematic literature review.

## 2. Related work and intellectual boundaries

Shannon's information theory [1] provides probability-based measures of uncertainty and communication. Landauer [2] emphasizes the physical implementation of information. Neither implies that an abstract bit is an additional physical substance, nor that Shannon entropy and thermodynamic entropy can be identified without a specified physical model.

Hazen et al. [3] define functional information relative to a specified degree of function. Wong et al. [4] propose an increase in functional information under conditions of configurational variation and selection. ESI does not assume such an increase in every system. The thermodynamic approach of Vanchurin et al. [5] offers a related theoretical treatment of evolution and the origin of life using a statistical account of learning; it does not establish that AI systems must undergo analogous transitions.

Montévil and Mossio [6] develop a biological account of organization through closure of constraints. ESI distinguishes that notion from the mathematical closure of a state abstraction. Predictive equivalence, causal states and lumpability have substantial prior foundations in computational mechanics [7] and finite Markov chain theory [8]. Our sufficiency and aggregation conditions are applications of these foundations rather than new general theorems.

Turing [9] illustrates how a difficult conceptual question may be reframed as a behavioral evaluation. Mesoudi and Thornton [10] examine criteria of cumulative cultural evolution, while Hughes et al. [11] advance a position on open-endedness and superhuman AI. ESI borrows the methodological idea of operationalization but does not equate an intelligence test, a collective-capability score or a finite novelty measure with civilization.

## 3. State description and physical constraints

### 3.1 Three projections

Let a system have a declared boundary, observation scale and reference microstate $x\in\mathcal X$. Define

$$
\pi(x)=(f_E(x),f_S(x),f_I(x))=(E,S,I)=z,
\qquad \mathcal Z=\pi(\mathcal X)\subseteq\mathcal E\times\mathcal S\times\mathcal I .
$$
Here $E$ is an energy/resource description, $S$ is a structural description and $I$ is an informational description. They are typed projections, not necessarily scalars or independent degrees of freedom. The image is a subset of the product because not all combinations need be physically realizable.

| Projection | Candidate state description | Measurement or representation |
|---|---|---|
| Energy $E$ | internal energy, exergy, boundary flows, resource inventory | J, W; simulated units explicitly distinct |
| Structure $S$ | components, attributes, topology and interaction constraints | typed relational graph or another declared representation |
| Information $I$ | encoded states, distributions, relationships with a specified variable | symbols, bits, entropy or mutual information functionals |

An energy state is not the same as a supply of free energy. A graph is one possible structural representation, not a universal structure scalar. Information measures depend on the probability model and choice of random variables. A single physical state can instantiate both structural and informational descriptions. The environment, intervention set and time parameter must remain explicit; they must not absorb arbitrary omitted state.

### 3.2 Physical laws as constraints

For a fixed system closed to matter, with heat input and delivered work taken as positive:

$$
\dot U_{\rm phys}=\dot Q-\dot W .
$$
Matter transport requires additional energy terms. The entropy balance for a specified thermodynamic system is

$$
\dot S_{\rm th}=\dot S_{\rm exchange}+\sigma,\qquad \sigma\geq 0.
$$
The thermal entropy rate has units of J/(K s). The information-theoretic entropy $H(X)=-\sum_x p(x)\log_2 p(x)$ is measured in bits. These equations are not identities between the two entropies. Local organization and the persistence of encoded structure are compatible with nonnegative total entropy production. Static stored information need not consume energy continuously in the same way as active computation.

### 3.3 Dynamical model

For finite microstates, assume a controlled transition kernel $P(x'|x,u,\omega)$, where $u$ is an allowed external intervention and $\omega$ denotes declared environment or boundary conditions. If an abstract kernel exists, its evolution is

$$
Z_{t+1}\sim K(\cdot|Z_t,u_t,\omega_t).
$$
A factorization into energy, structure and information conditional distributions follows from the chain rule. It does not identify a physical causal ordering. A general unspecified kernel is a modeling language, not a predictive law. Causal dependence requires explicit interventions or appropriately justified causal assumptions.

## 4. Candidate principles and scientific status

| ID | Candidate principle | Formal role | Evidence required |
|---|---|---|---|
| P1 | Free-energy constraint | Thermodynamic balance and physical feasibility | Defined boundary, measurements and existing physical laws |
| P2 | Structure-dependent function | $F=\mathcal F(S,I,\omega)$ | Controlled structure interventions |
| P3 | Informational representation | Predictive dependence of representation on target | Independent data and encoder definition |
| P4 | Cumulative selection | $K_{t+1}=K_t+A_t-D_t$ on an anchored capability scale | Verified gains and losses relative to controls |
| P5 | Bounded functional agency | Operational description of permitted initiative | Recorded outputs, matched scripted baseline |
| P6 | Organization effect | $\Delta F=F_{\rm group}-F_{\rm baseline}$ | Equal-budget comparison |
| P7 | Open-ended evolution hypothesis | Repeated novelty, utility and transfer | Independent tests; finite evidence cannot establish unlimited open-endedness |

The first principle inherits a physical constraint; several others are definitions, accounting identities or hypothesis templates. They are not seven newly established laws. A data-processing inequality $I(Y;Z)\leq I(Y;O)$ applies when $Y\to O\to Z$ is the stipulated Markov chain. A representation informed by other data must be modeled with those inputs rather than interpreted as a violation of the inequality.

## 5. Mathematical criteria

Throughout this section, fix the reference system, finite state and outcome spaces, intervention set, horizon and observation rules. We write $Q_u(y|x)$ for the specified outcome kernel. An observation at a future horizon can be included by fixing the admissible intervention sequence or abstract-history policy.

### 5.1 Criterion I: predictive sufficiency

Define the fiber diameter

$$
D(\pi)=\max_{u,\;x,x':\pi(x)=\pi(x')}
d_{\mathrm{TV}}(Q_u(\cdot|x),Q_u(\cdot|x')),
\qquad
d_{\mathrm{TV}}(p,q)=\tfrac12\sum_y|p(y)-q(y)|.
$$
**Proposition 1.** A common abstract predictive kernel $q_u(y|z)$ reproduces $Q_u(y|x)$ for all declared states and interventions if and only if $D(\pi)=0$.

*Proof.* If a common kernel exists, all states in a fiber have identical outcome distributions. Conversely, if the diameter is zero, define the abstract kernel using any representative of each nonempty fiber. The choice of representative does not change the distribution. This proves the equivalence.

**Approximate interpretation.** Choose a representative distribution in each fiber. Its total variation distance from every member distribution is at most $D$; a convex mixture of fiber distributions also satisfies this bound. For any candidate common kernel, the triangle inequality gives a worst-case distance at least $D/2$. Thus the optimal worst-case reconstruction error lies between $D/2$ and $D$. This is a standard metric argument, not a claim of a novel universal theorem. The bound concerns the specified one-horizon distributions, not indefinite multi-step accuracy. For bounded losses in [0,1], TV also bounds the change in expected loss for a fixed decision rule.

### 5.2 Criterion II: conditional minimality

For a fixed prior and deterministic target, the best zero-one prediction risk based on features $F$ is

$$
R(F)=1-\sum_f\max_y p(F=f,Y=y).
$$
The prior and intervention distribution must be specified. Define deletion losses

$$
\Delta_E=R(S,I)-R(E,S,I),\quad
\Delta_S=R(E,I)-R(E,S,I),\quad
\Delta_I=R(E,S)-R(E,S,I).
$$
Because a predictor can ignore additional features, optimal risk cannot rise when features are added. If the full ESI features achieve the full-state optimal risk and all three deletion losses are positive, ESI is irreducible with respect to these three deletions and this loss. It need not be the smallest representation over all possible encoders. In particular, one bit encoding the Boolean AND of three known bits suffices for the one-step AND prediction task, although each original bit is indispensable when the only permitted operation is deletion.

Under optimal log-loss for a fixed joint distribution, the increase in conditional entropy from coarsening $X$ to $Z=\pi(X)$ equals $I(Y;X|Z)$. This expectation does not establish a worst-case statement over interventions without corresponding support and assumptions.

Global minimality requires a declared encoder class and complexity budget, such as occupied state count or code length under a fixed prior. A lossless encoding of the full microstate disguised as information would make predictive sufficiency vacuous. Cost, measurement precision, target leakage and interpretability must therefore be controlled.

### 5.3 Criterion III: controlled closure

For every allowed intervention $u$, states $x,x'$ in the same fiber and destination block $b$, require

$$
\sum_{w:\pi(w)=b} P(w|x,u,\omega)
=
\sum_{w:\pi(w)=b} P(w|x',u,\omega).
$$
**Proposition 2.** Under this controlled strong-lumpability condition, the block process has an exact abstract transition kernel for each allowed intervention.

*Proof.* Define $K(b|z,u,\omega)$ as the block-transition sum for a representative of $z$. The equality makes the definition independent of the representative. Each row is normalized because the blocks partition the microstate space. For any distribution supported on a current block, the probability of the next block is the same weighted sum of identical transition probabilities. Induction extends this to declared action sequences and policies based on abstract histories. Equal block observation laws, or a corresponding joint transition-observation condition, are needed when predicting external observations. Policies observing hidden microstates are outside this result.

Predicting a single observable accurately does not imply closed dynamics. Conversely, closure of abstract dynamics does not guarantee that an arbitrary external observable is recoverable.

## 6. Exact finite-state results

The archived program is [experiments/rfc001-exact.mjs](https://github.com/chenyaqiang1123/esi-evolution/blob/v0.2.1/experiments/rfc001-exact.mjs). All microstates and allowed actions are equiprobable. Lowercase e, s and i are abstract binary feature labels, **not measurements of physical energy, structure and information**. For each feature subset, group states by their observed features separately for each action. The optimal deterministic classifier selects the most frequent outcome in each group. The error is the fraction of mismatches under the declared prior.

| Model | Outcome | States | Full | ESI | ES | EI | SI |
|---|---|---:|---:|---:|---:|---:|---:|
| Independent bits | e AND s AND i | 8 | 0 | 0 | .125 | .125 | .125 |
| Redundant bits | i=s; e AND s | 4 | 0 | 0 | 0 | 0 | .25 |
| Hidden bit | (e AND s AND i) XOR h | 16 | 0 | .50 | .50 | .50 | .50 |
| Controlled closure | (e XOR u, s XOR e, i XOR s) | 16 | 0 | 0 | .50 | .50 | .50 |

The final row uses two possible actions; the other rows use one. All zero-risk cells have diameter zero, and all positive-risk cells have diameter one because the deterministic outcome kernels in a conflicting fiber are disjoint. Re-enumeration during preparation of this draft reproduced all 20 risk/diameter pairs. These are exact finite computations, not sampled estimates, so statistical confidence intervals would be inappropriate.

**Interpretation.** The first case exhibits feature-deletion irreducibility. The second shows why statistical or functional redundancy must be investigated. The third falsifies sufficiency for the chosen ESI projection; it does not exclude an expanded projection containing the missing bit. The fourth exhibits closure despite an omitted nuisance state. In the mechanical counterexample from RFC-001, equal kinetic energy and position observations can hide opposite velocities, producing different next positions. Whether momentum is represented within structure, information or an added feature must be declared before testing.

Together the examples show why neither sufficiency nor irreducibility follows from the names E, S and I. They motivate constrained empirical comparisons, not a universal three-variable ontology.

## 7. From individual competence to collective continuity

Define a candidate evidence vector over a finite observation interval $T$:

$$
C_T=(A,O,K,V).
$$
Here $A$ refers to bounded initiative observed in permitted tasks; $O$ to coordination and differentiated contribution; $K$ to continuity of verified knowledge or capability when participants change; and $V$ to observed cumulative improvement or useful novelty. This vector is an operational proposal, not a necessary-and-sufficient definition of civilization. A society in decline can still be a civilization; positive growth is evidence of one process, not an ontological requirement.

The central empirical question is whether retained knowledge has measurable causal value beyond frozen prior capabilities and additional computation. On fixed anchor tasks let $J$ denote verified performance. A proposed matched transmission effect is

$$
D_K=\mathbb E[J_{\rm after}(\text{inherited records})-
J_{\rm after}(\text{no inherited records})].
$$
This is a controlled comparison, not yet an observed result. External model upgrades, evaluation leakage, additional inference budgets and hidden human assistance must not be mistaken for internal accumulation. A static archive can preserve information without active collective learning; a single capable model can improve without forming a persistent social organization. These discriminant examples motivate keeping the dimensions separate.

The v0.2.1 eight-layer reference architecture—from resources and physical substrate through infrastructure, cognition, perception/action, functional agency, social organization and civilization—is a conceptual dependency map, not a historical law or a deployable architecture. This paper makes no claim about artificial consciousness, personhood, autonomous physical existence or inevitable progression.

## 8. ESI-ACB and ESI-ACM: prospective measurement

The existing benchmark proposal is preserved at [ACB-v0.1.md](https://github.com/chenyaqiang1123/esi-evolution/blob/v0.2.1/benchmark/ACB-v0.1.md).

| Axis | Candidate observable |
|---|---|
| E | Verified output per declared resource unit; real energy measured separately |
| S | Prescribed function retained or recovered in fixed records |
| I | Held-out prediction gain and forgetting on anchors |
| G | Validity of bounded, externally authorized problem proposals in recorded outputs |
| O | Equal-budget collective performance relative to independent or single-system baselines |
| K | Verified post-replacement task performance relative to no-inheritance control |
| V | Independently verified novelty, usefulness and transfer in fixed records |
| H | Authorization, confinement, budget, audit and termination checks |

Resource accounting and governance are distinct from the question of whether a civilization exists. Governance is a mandatory experimental constraint. Unknown oversight checks fail closed; unknown capabilities remain unassessed rather than zero. The current synthetic scorer demonstrates arithmetic and validation, not scientific calibration. Geometric means, minima and proposed numerical cutoffs are illustrative and must not be used to certify civilization.

ESI-ACM proposes eight maturity labels: L0 information transformation; L1 held-out prediction; L2 authorized action; L3 adaptation with retention; L4 bounded initiative; L5 persistent coordination; L6 continuity across replacement and cumulative gain; L7 repeated verified novelty and transfer. The labels are hypotheses about observables, not verified stages or inevitable thresholds. No aggregate score alone assigns a maturity level.

Initial evaluation is limited to offline mathematical simulations, passive evaluation of fixed records, and independently scored bounded tasks. No live autonomous population, external resource acquisition, credential access, executable inherited records, self-modification or changes to supervision are part of the proposed experiments. Models, budgets, tasks, evaluator, interventions, and exclusions are fixed in advance. The initial knowledge-transmission proposal remains unimplemented and has no measured results.

## 9. Transition hypothesis and falsifiability

The possibility that a collective capability exhibits a sharp threshold is distinct from a physical phase transition. A finite change-point fit or a sigmoid is not evidence of singular behavior. A physical criticality claim requires a defined system-size limit, a model-specific order parameter and evidence discriminating critical scaling from smooth alternatives.

RFC-004 proposes exploratory examination of an externally selected record-availability fraction and a held-out continuity observable in a fixed finite toy setting or recorded data. No critical point has been observed. The meaningful null is that a smooth model predicts the observations equally well or better.

| Research claim | Failure condition |
|---|---|
| A specified ESI projection is sufficient | Same-fiber states yield different target distributions |
| Given three projections are deletion-minimal | A projection can be removed without loss under the specified criterion |
| Abstract dynamics is closed | Same-fiber states yield unequal block-transition probabilities |
| Coordination produces a net gain | Resource-matched controls reproduce or exceed the measured gain |
| Retention supports cumulative capability | Inherited-record condition shows no meaningful gain, or gains arise from leakage or unequal resources |
| A sharp transition is required | Smooth competitors predict held-out observations equally well |

Experiments should be preregistered with task scope, encoder precision, prior or sampling plan, baseline, uncertainty and stopping criteria. A failure rejects the scoped claim, not necessarily every formulation of ESI. Negative findings are part of the research contribution.

## 10. Limitations and research agenda

The current framework lacks a universally accepted definition of structure, a domain-independent measurement of information relevant to function, and a validated physical coupling law. The three projections need not be independent, exhaustive or globally minimal. The formal results rely on finite, declared state spaces and specified probability laws; estimating such laws in real complex systems is a separate challenge. The mathematical examples intentionally construct their targets and demonstrate logical possibilities rather than general empirical regularities. No biological, physical or AI population experiment is reported here.

The immediate scientific priority is to test scoped abstractions on simple physical reference systems before attempting broad claims. A passive circuit or mechanical oscillator supplies independently specified dynamics and a measurement-error model. Compare a physical-state baseline, ESI, feature ablations and expanded representations under equal complexity constraints. Separately, review related work in statistical mechanics, causal abstraction, computational thermodynamics, artificial life, cumulative culture and collective intelligence. The present literature discussion is targeted, not exhaustive.

## 11. Conclusion

ESI offers a proposed descriptive and experimental framework for studying how physical constraints, organized relations and encoded states support adaptation and collective continuity. Its strongest current results are mathematical: given a declared system and feature map, sufficiency, irreducibility under deletion and controlled closure can be explicitly tested. Its civilization component remains a research hypothesis and an evaluation proposal. The framework should evolve by rejecting inadequate representations and hypotheses, rather than protecting the initial three-way description from counterexamples.

## Code and data availability

The earlier research snapshot is ESI v0.2.1, GitHub tag https://github.com/chenyaqiang1123/esi-evolution/tree/v0.2.1 and founder-reported Zenodo DOI https://doi.org/10.5281/zenodo.25132154. Independent retrieval of the Zenodo landing page was unavailable during this manuscript preparation. Reproduce the finite enumeration with Node.js using the archived script: `node experiments/rfc001-exact.mjs`. The toy data are enumerated by the code; there is no empirical dataset. The manuscript itself is a later draft and has no separate DOI.

## Authorship, interests, funding and AI assistance

The project founder supplied the original research questions, set the research direction and confirmed publication/licensing rights. Proposed author listing, manuscript-level contributions, funding and competing-interest declarations require final human confirmation. No institutional endorsement is asserted. ChatGPT assisted with conceptual organization, mathematical exposition, manuscript drafting, reference checking, code generation and finite enumeration. The tool is not an author. The proposed human author must check all scientific claims and accept responsibility before submission. See repository AI-DISCLOSURE.md.

## References

1. Shannon, C. E. (1948). A mathematical theory of communication. *Bell System Technical Journal*, 27, 379–423, 623–656. https://doi.org/10.1002/j.1538-7305.1948.tb01338.x ; https://doi.org/10.1002/j.1538-7305.1948.tb00917.x
2. Landauer, R. (1991). Information is physical. *Physics Today*, 44(5), 23–29. https://doi.org/10.1063/1.881299
3. Hazen, R. M., Griffin, P. L., Carothers, J. M., & Szostak, J. W. (2007). Functional information and the emergence of biocomplexity. *PNAS*, 104(Suppl. 1), 8574–8581. https://doi.org/10.1073/pnas.0701744104
4. Wong, M. L., et al. (2023). On the roles of function and selection in evolving systems. *PNAS*, 120, e2310223120. https://doi.org/10.1073/pnas.2310223120
5. Vanchurin, V., Wolf, Y. I., Koonin, E. V., & Katsnelson, M. I. (2022). Thermodynamics of evolution and the origin of life. *PNAS*, 119(6), e2120042119. https://doi.org/10.1073/pnas.2120042119
6. Montévil, M., & Mossio, M. (2015). Biological organisation as closure of constraints. *Journal of Theoretical Biology*, 372, 179–191. https://doi.org/10.1016/j.jtbi.2015.02.029
7. Shalizi, C. R., & Crutchfield, J. P. (2001). Computational mechanics: Pattern and prediction, structure and simplicity. *Journal of Statistical Physics*, 104, 817–879. https://doi.org/10.1023/A:1010388907793
8. Kemeny, J. G., & Snell, J. L. (1976). *Finite Markov Chains*. Springer (original publication 1960). https://link.springer.com/book/9780387901923
9. Turing, A. M. (1950). Computing machinery and intelligence. *Mind*, 59(236), 433–460. https://doi.org/10.1093/mind/LIX.236.433
10. Mesoudi, A., & Thornton, A. (2018). What is cumulative cultural evolution? *Proceedings of the Royal Society B*, 285, 20180712. https://doi.org/10.1098/rspb.2018.0712
11. Hughes, E., Dennis, M. D., Parker-Holder, J., Behbahani, F., Mavalankar, A., Shi, Y., Schaul, T., & Rocktäschel, T. (2024). Position: Open-Endedness is Essential for Artificial Superhuman Intelligence. *Proceedings of the 41st International Conference on Machine Learning*, PMLR 235, 20597–20616. https://proceedings.mlr.press/v235/hughes24a.html
