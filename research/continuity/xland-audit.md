# XLand-MiniGrid native environment contract: controlled drift

The failed reader gates in PR #34/#35 motivate a programmatically scored
action environment rather than more weak QA instrument tuning. This
audit uses the published [XLand-MiniGrid](https://proceedings.neurips.cc/paper_files/paper/2024/hash/4d8a58a62c1a85ebb2cbea798c2779e2-Abstract.html)
(NeurIPS 2024 Datasets and Benchmarks) implementation, not a new
dataset or an ESI novelty claim.

## Protocol and invariant checks

- Official [small-1m](https://huggingface.co/datasets/Howuhh/xland_minigrid)
  artifact at revision `430ac76a22b99d860c39944d6904d6d4cc2763e4`:
  exact 14,230,425-byte compressed blob and SHA-256 verified, 1 million
  tasks. The upstream artifact is a compressed pickle; do not call the
  default mutable-URL/unrestricted loader. Accept only the pinned blob,
  cap decompression, restrict globals, replace JAX's array reducer with
  numeric buffer reconstruction and validate shapes/types. This is not
  a general untrusted-pickle sandbox. No source datasets redistributed.
- Python 3.12 with isolated CPU JAX 0.4.38 and xminigrid 0.9.3.
  Use native XLand-MiniGrid-R1-9x9, native 5x5x2 egocentric transparent
  field of view, max 128 steps. The native observation is not
  occlusion-aware. Action space: forward, turn right/left, pick up,
  put down, toggle (six integer actions).
- Select 48 distinct development source IDs with at least two directional
  rules by fixed NumPy seed 20261220; 498,188 of one million qualify.
  Two fixed reset seeds per world. This is a development contract audit,
  not evaluation of all eligible worlds or a held-out test.
- For each world and reset seed: unchanged, rotate one directional rule
  clockwise (fixed index chosen from source ID), rotate all directional
  rules clockwise. Change only directional opcode in the same family
  (tile-relative or agent-relative); preserve operands, output tile,
  rule order, number of rules, goal, initial tiles and reset key.
  Report actual edited/active fraction; all-directional is not
  necessarily all-active. These are derived variants, not official
  leaderboard tasks. Rotating rules is a narrow drift family.
- Verify exact reset repeat (including keys), paired initial grid,
  position, direction, pocket and native observation. Public view
  contains only observation, reward, done and programmatic goal success;
  no hidden rule/goal encoding, full state, seed or source ID. The
  Python adapter is trusted harness code, not a security boundary for
  arbitrary in-process policies; future agent I/O must be serialized.
  Reject invalid actions and post-terminal steps; no implicit reset.
- First apply identical 128-step seeded open-loop random probes to
  each paired condition, with terminal states frozen. Record actual
  episode steps and first differing **public** observation/reward/done/
  discount versus unchanged. Random probe success is not a competitive
  baseline or evidence about knowledge transfer.
- Separately use a **privileged diagnostic only**: from the unchanged
  world's initial full grid and the first edited hidden rule, construct
  a static shortest-pose navigation or pickup/place attempt to trigger
  that rule. Execute the same bounded prefix in all three conditions,
  recording only length, public divergence and incidental programmatic
  goal success. Failed/missing plans remain counted, and other rules may
  invalidate static paths. The actual native environment verifies every
  transition. Do not expose this planner, hidden rules, plans or reset
  keys to normal agents. This probe establishes observable drift, not
  full-task solvability or a memory benefit.

## Local result: 2026-12-20

48 source worlds × 2 resets × 3 variants = 288 paired audit rows. Six
unit tests and all CI-format validation checks pass locally. Two local
executions of the same protocol (the second adds explicit key/pocket
checks) produce identical serialized row and metadata bytes.

| Condition | Mean edited/active share | Random public divergence (of 96) | Privileged probe public divergence (of 96) | Random goal successes |
|---|---:|---:|---:|---:|
| Unchanged | 0% | reference | reference | 1 |
| One directional rule | 40.28% | 12 | 84 | 2 |
| All directional rules | 89.76% | 18 | 84 | 2 |

A privileged trigger plan exists for 85/96 paired layouts. First
public difference median is 12 steps on both changed conditions (vs 88
and 56 under random probing, respectively). Incidental targeted goal
success: unchanged 4/96, one-rule 0/96, all-directional 2/96; the
planner was not designed to solve goals. Public divergence is not
proof of task-relevant drift, nor of equivalent difficulty.
Do not infer a dose-response curve from these two conditions.

[Exact local output ZIP as Base64](../../archive/evidence/continuity-xland-local-2026-12-20.zip.b64)
and [hashes, aggregates, and protocol metadata](../../archive/evidence/continuity-xland-local-2026-12-20.json).

## Gate before a memory experiment

The environment contract and drift observability are established for
this sampled CPU audit, but **goal feasibility is not yet established**
for paired variants. Random goal success is too sparse for a meaningful
memory comparison. Next build an evaluator-only bounded planning witness
using native transitions, verify goal-reaching action chains in both
variants, quantify rejected/unsolved cases and difficulty shifts, then
freeze the viable development worlds and separate held-out IDs.

Only after the feasibility gate run reset vs curated traces vs typed
non-executable records vs centralized exploration with identical total
action/write/read budgets. Independent reader implementations must use
the same public interface and have demonstrably nondegenerate task
success. Cross-model heterogeneity, byte ceilings and controlled drift
must be jointly measured. No model inference, energy or knowledge
advantage is claimed by this audit.

Reproduce with isolated dependencies:

```sh
python -m pip install -r experiments/continuity/requirements-xland.txt
python -m unittest discover -s tests -p test_xland_audit.py -v
python -m experiments.continuity.xland_audit /path/to/small_1m_v3 --output xland-audit.json
```


## Independent CI replay

[CI run 50645051464](https://github.com/chenyaqiang1123/esi-evolution/actions/runs/50645051464)
passed the full XLand workflow. The downloaded artifact 17372923660
matches GitHub's ZIP digest. All 288 paired rows, every field, and all
metadata match the local audit; the JSON bytes are identical
(SHA-256 `a415b575eec0dc67df036621657bbe8820174f22cb5eba0f8f2138dc30e78daf`).
No timing measurements are included in this deterministic replay claim.
This confirms the measured contract, not equal task feasibility or a
knowledge transmission effect.

[Exact CI output ZIP as Base64](../../archive/evidence/continuity-xland-ci-2026-12-20.zip.b64)
and [manifest comparing local and CI](../../archive/evidence/continuity-xland-ci-2026-12-20.json).
