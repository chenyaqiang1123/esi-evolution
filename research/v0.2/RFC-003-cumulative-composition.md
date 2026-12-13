# RFC-003 / EXP-012 — Compositional novelty and verified functional improvement

Status: candidate v0.2.8; finite mathematical reference example. Copyright © 2026 yaqiang.chen. SPDX-License-Identifier: CC-BY-4.0. New original text licensed under https://creativecommons.org/licenses/by/4.0/ ; code MIT. AI assistance disclosed.

## 1. Scope

Distinguish persistence, recombination, functional novelty and verified improvement. The following is a static truth-table enumeration of externally specified Boolean functions, not an innovation-generating agent, learning system or open-ended evolution experiment. There are no executable inherited artifacts, autonomous updates, live populations or resource acquisition. The entire finite domain and candidate family are fixed by the experimenter. Mesoudi & Thornton (2018), https://pmc.ncbi.nlm.nih.gov/articles/PMC6015846/ , distinguish variation, transmission, improvement and repetition. Caldwell et al., https://pmc.ncbi.nlm.nih.gov/articles/PMC6916575/ , review methods for experimental assessment of cumulative culture. The present example is much narrower than those cultural processes.

## 2. Finite compositional space

Let x1,...,xn be independent binary inputs, and let the candidate functions be nonempty positive conjunctions f_A(x)=AND over j in A of x_j, for nonempty subsets A of {1,...,n}. Only binary AND gates and primitive variable leaves are allowed. There are no constants, negations or other operations in this family.

Every distinct subset gives a distinct full truth table: for unequal subsets choose a variable present in one but not the other, set it to zero and all others to one. For a formula involving k distinct variables at least k leaves and hence k-1 binary gates are needed. A conjunction tree achieves that bound. The same lower bound holds for a single-output connected binary-gate DAG with these leaves (at most b+1 distinct input nodes for b gates). Thus the number of distinct functions with at most b gates is

\[
N(n,b)=\sum_{k=1}^{\min(n,b+1)}{n\choose k}.
\]

The unrestricted count is 2^n-1, which is finite for fixed n. This counts mathematically distinct functions in a particular family, not inventions, useful technologies, reachable physical structures or open-ended creativity. It is elementary combinatorics and not a novel scientific law.

## 3. Fixed task and reference comparisons

n=4. Declare target y=x1 AND x2 AND x3 AND x4. Evaluate every truth table on all 16 equally weighted input assignments. Balanced accuracy is the mean of sensitivity and specificity. The positive class has only one input; an always-zero prediction has 93.75% ordinary accuracy but 50% balanced accuracy. This constant is a diagnostic outside the conjunction family.

| AND gate budget b | distinct functions | best balanced accuracy |
|---:|---:|---:|
| 0 | 4 | 0.766667 |
| 1 | 10 | 0.900000 |
| 2 | 14 | 0.966667 |
| 3 | 15 | 1.000000 |

A predetermined sequence of records represents x1, x1 AND x2, x1 AND x2 AND x3, and the four-variable conjunction. It is supplied by the experimenter, not discovered. Each new formula extends the previous mathematical expression by one gate; unfolded logical costs are 0,1,2,3. A final one-gate-only reset class from raw primitives reaches at most 0.9 balanced accuracy. A three-gate centralized reference reaches 1.0, the same as the prescribed retained sequence. This is a comparison of representational classes, not a timed construction or a simulated intergenerational population. In particular the earlier truth table is an externally supplied, input-indexed non-executable record, not a free new physical sensor. Reusing it assumes access to the original input assignment. The three logical gates are an illustrative accounting convention, not measured runtime, memory, search, transfer or energy costs. No equal-total-resource advantage over a centralized system is established.

## 4. Novelty does not imply validity

The expressions x1 AND x2 and x2 AND x1 are syntactically different but semantically identical. A different expression x1 OR x2, outside the conjunction class, agrees with the first on the eight assignments with x1=x2, but disagrees on all eight assignments with x1!=x2. Overall agreement is 0.5. A restricted validation set can falsely accept a new function. These deliberately selected complementary subsets demonstrate coverage bias, not randomly sampled generalization or independent empirical testing.

For a declared finite domain D, a semantic novelty indicator for a proposed function f relative to a fixed reference library L is 1 if its full evaluation vector differs from every member's vector, otherwise 0. For an independently specified task and loss, improvement is baseline risk minus candidate risk. Novelty and improvement are separate measurements. A new function can be worse, and a functionally identical implementation may still improve resource efficiency. A finite test suite cannot establish novelty outside its evaluated domain.

## 5. Implications for ESI-ACB-V

Keep distinct: (i) a new observable function relative to a specified reference; (ii) demonstrated task gain or resource gain; (iii) provenance and evidence of reuse in independently verified later artifacts. These are proposed evidence fields, not a certification of civilization. Use fixed, already collected, non-executable records for future evaluation, a reference library, predeclared test coverage and matched controls. No procedures for autonomous self-improvement or generation of new tasks are supplied. No empirical novelty, physical measurement or open-endedness is established.

The current result supports only a narrow claim: compositional freedom can enlarge a finite function family, and the resulting capability depends on validation scope and the admitted operators. The same gain can arise within a single system. An ESI-specific advantage over standard compositional models remains unproven.

## 6. Reproduction

Run node experiments/rfc003-cumulative-composition.mjs. Enumerates the 15 nonempty subsets of four variables and all 16 assignments; 20 explicit checks passed in a JS runtime. Raw outputs: experiments/rfc003-cumulative-composition-results.json. Independent reproduction and empirical evaluation remain pending.
