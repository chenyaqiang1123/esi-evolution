# ESI Evolution Framework

**Energy · Structure · Information | An open research framework for the emergence of intelligent civilizations**

[简体中文](README.zh-CN.md) · [Theory](theory/ESI-v0.1.md) · [Benchmark](benchmark/ACB-v0.1.md) · [References](REFERENCES.md) · [Roadmap](ROADMAP.md)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25132154.svg)](https://doi.org/10.5281/zenodo.25132154)

**Status:** v0.2.1 archived research snapshot — unvalidated research proposal, not established physical law. Published for open research and review under the repository's MIT license.

## Research question

How can systems subject to physical constraints organize energy, structure and information into persistent, adaptive intelligence, and under what conditions can a population of intelligent systems exhibit cumulative, civilization-like evolution?

ESI distinguishes physical constraints, definitions, testable hypotheses and normative safety requirements. It does not assume that complexity must increase, that intelligence implies consciousness, or that AI civilization is inevitable.

## Framework

```mermaid
flowchart TD
  E[Energy and physical constraints] --> S[Structure and interaction]
  S --> I[Information and representation]
  I --> S
  S --> E
  I --> L[Learning and prediction]
  L --> A[Bounded agency]
  A --> O[Organization and governance]
  O --> K[Cumulative transmission]
  K --> V[Open-ended evolution hypothesis]
```

Arrows indicate conceptual dependencies and feedback, not necessary historical stages.

The state description is $X_t=(E_t,S_t,I_t)$, with boundary conditions $\Omega_t$ and a transition kernel $P(X_{t+1}\mid X_t,\Omega_t)$. This is a modeling vocabulary, not yet a predictive equation. The civilization candidate combines functional agency, organization, transmission and evolution, subject to resources and governance.

## Research tracks

- **ESI theory:** three descriptive dimensions; seven candidate principles; falsification criteria.
- **ESI-ACB:** Artificial Civilization Benchmark; eight capability dimensions; independent safety gate.
- **ESI-ACM:** Artificial Civilization Maturity; operational levels L0–L7, not a certification standard.
- **Experiments:** reproducible, resource-bounded simulations and comparative measurements. This release implements only a scoring demonstration, not an autonomous agent or a complete benchmark.

## Quick start

Python 3.10+; standard library only. No network, API key, external tools or agents are needed.

```sh
python -m benchmark.score benchmark/example.json
python -m unittest discover -s tests -v
```

The example scores are synthetic. Thresholds are placeholders, not empirical cutoffs or proof of civilization.

## Repository

- `theory/`: theory in Chinese and English overview, definitions and hypotheses
- `benchmark/`: protocol, sample record and scoring utility
- `experiments/`: proposed first experiment
- `tests/`: tests for scoring only
- `REFERENCES.md`: research antecedents
- `ROADMAP.md`, `CONTRIBUTING.md`, `SECURITY.md`: review and governance

## Contributing and citation

We welcome counterexamples, replication, formalization and negative results. See [CONTRIBUTING.md](CONTRIBUTING.md). Cite the version and, after publication, the tagged commit. See [LICENSE](LICENSE) for the repository license. Project founder: **yaqiang.chen (陈亚强), Independent Researcher**. See [AUTHORS.md](AUTHORS.md), [CITATION.cff](CITATION.cff), [ORIGIN.md](ORIGIN.md), [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [AI-DISCLOSURE.md](AI-DISCLOSURE.md), and [LICENSES.md](LICENSES.md). Code and previously MIT-licensed materials retain MIT; new original theoretical documents will be explicitly marked CC BY 4.0. Archived v0.2.1: [DOI 10.5281/zenodo.25132154](https://doi.org/10.5281/zenodo.25132154). Manuscript author list remains pending.

## v0.2 research proposals

See [the five core questions](research/v0.2/README.md) for proposed formalization, falsification and evaluation criteria. These are draft research plans, not new validated results.
