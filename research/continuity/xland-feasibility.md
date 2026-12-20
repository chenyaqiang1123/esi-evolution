# XLand native feasibility witness gate

This is the next gate defined in the [native environment audit](xland-audit.md)
and deliberately not a new toy environment. The controlled benchmark
uses the same pinned official XLand-MiniGrid dataset, same 48 sampled
development worlds and two reset seeds, same unchanged/one-directional-rule/
all-directional-rule variants, same native environment and 128 action cap.

## Method

A privileged evaluator proposes navigation/pick/place/near macros using
the full initial/current native grid, agent pose and pocket, goal and
rule encodings. Prioritize goal materials and recursively relevant rule
inputs. Static navigation may be wrong after a rule fires; all proposed
actions are executed by the pinned native simulator, not a replacement
rule engine. Best-first search retains physically distinct states, with
the shortest seen prefix for each state (grid, position, direction, pocket);
this is justified for this deterministic pinned implementation, not other
environments with stateful RNG/carry. Score is a heuristic over material
availability/distance; it is not admissible, and the search is incomplete.

- Max 36 expanded states per episode, max 16 proposed macros per expansion
  (including all six primitive actions), max 32 actions per macro, max
  128 actions on a witness. These are evaluator search limits, not model
  exploration allowances.
- For every proposed success, independently replay the complete primitive
  prefix from the original native reset state using scalar native steps.
  Require a positive terminal goal reward and zero discount, exact action
  count, and no actions after terminal. Preserve all failures as unknown;
  do not equate bounded search failure with infeasibility.
- Archive per-arm counters, witness length and witness SHA-256 only.
  The privileged plans, full grids, goal encodings and feasibility labels
  must never cross the future model-facing serialized boundary.
- Evaluator selection is on the pre-existing development world roster.
  Future held-out IDs must be fixed before their outcomes are inspected;
  report all attempted layouts and excluded cases, and avoid sampling on
  one model's success.

This witness test asks whether the benchmark supports nondegenerate
goal-reaching tasks under controlled drift, not whether memory helps.
It does not establish relative difficulty, optimal plan length, physical
energy or an ESI law. Compare paired witnesses across conditions and
retain the entire denominator. For future model trials, do not provide
private evaluator-derived traces as notes; use only prior-agent public
observations and outputs. A separate public-only policy must demonstrate
nondegenerate success before the cross-model transfer test is interpretable.

Reproduce:
```sh
python -m pip install -r experiments/continuity/requirements-xland.txt
python -m unittest discover -s tests -p test_xland_feasibility.py -v
python -m experiments.continuity.xland_feasibility /path/to/small_1m_v3 --output feasibility.json
```

## External challenge to the memory interpretation

XLand's [original benchmark paper](https://arxiv.org/abs/2312.12044)
and [XLand-100B (ICLR 2025)](https://github.com/dunnolab/xland-minigrid-datasets)
already study adaptive/in-context reinforcement learning. Do not claim
novelty merely from cross-episode memory. The October 2026 preprint
[Memory or a Clock?](https://arxiv.org/abs/2610.33816) reports that
supplying elapsed step to a memory-free controller closed much of its
apparent gap against an LSTM on its particular XLand setting, with
substantial map and evaluation variance. This is an external result,
not a replication in this project.

Consequently the next handoff round must expose elapsed step and
remaining action count identically in **every** arm (including reset and
centralized), hold model/system prompt and sampling policy fixed within
reader contrasts, pair on source world and layout seeds, and report
success separately from step-discounted reward. Repeated seeds/model
calls and source-world clustered uncertainty are required for model
generalization claims. Fix the held-out set, inference budget and primary
contrast before examining test results. The goal is the *incremental*
value of a bounded, non-executable handoff under reader replacement
and rule drift, not classic recurrence or clock access.

For DeepSeek, MiniMax, Kimi, Gemini or other provider endpoints use the
same public observation serialization, clock, action parser,
total exploration allowance, bytes and scoring. Record exact
model identifiers, provider token fields (including cached/probe/output
where disclosed), calls, wall clock, failures and cost; no physical joule
conversion from tokens. Deny privileged planner/state, prior thread or
provider continuation IDs in the reader request. If only API offers
nonidentical tokenizers, match bytes and actions and report token budgets
separately; exact cross-provider compute equality is not assumed. No
paid model call has been made in this gate.

## Full local result (2026-12-20)

All 288 rows match the exact prior audit roster. Four new unit tests pass; full CPU run took 208.216 s.

| Arm | Witnessed / 96 | Median successful witness steps | Max witness steps |
|---|---:|---:|---:|
| unchanged | 81/96 | 17 | 35 |
| one_directional_rule | 81/96 | 17 | 38 |
| all_directional_rules | 83/96 | 18 | 34 |

77/96 paired layouts have witnesses in all three conditions, from 43/48 worlds; 34/48 worlds have witnesses in all conditions for both resets. 245/288 episodes have a replay-verified witness. Remaining episodes are bounded-search unknowns, not proven impossible. The results are sufficient to support a development feasibility pool but not to infer agent success or generalization. Do not condition headline test estimates on planner success; report the selection and all attempted layouts.

[Archived derived JSON ZIP (base64)](../../archive/evidence/continuity-xland-feasibility-local-2026-12-20.zip.b64) and [manifest](../../archive/evidence/continuity-xland-feasibility-local-2026-12-20.json). Independent full CI replay is required before merging.
