"""Audit a native XLand-MiniGrid drift adapter; no knowledge advantage claim."""
import argparse
import bz2
from collections import Counter, deque
import hashlib
import io
import json
from pathlib import Path
import pickle
import platform

import numpy as np

DATA_REV = "430ac76a22b99d860c39944d6904d6d4cc2763e4"
DATA_SHA256 = "c9c8ec0ec06d6337481e07c13872cd89df201e787093fc718e7ec368910195bf"
DATA_BYTES = 14230425
UNCOMPRESSED_BYTES = 69000712
ENV_NAME = "XLand-MiniGrid-R1-9x9"
WORLDS = 48
SEEDS = (19461, 27671)
STEPS = 128
SELECTION_SEED = 20261220
POLICIES = ("unchanged", "one_directional_rule", "all_directional_rules")
ACTION_COUNT = 6


def _reconstruct_numpy_only(fun, args, state, aval):
    # The pinned artifact serializes JAX arrays with a NumPy state reducer.
    # Never call its provided reducer. Decode the validated integer buffer.
    if fun is not np._core.multiarray._reconstruct or len(args) != 3 or args[0] is not np.ndarray:
        raise ValueError("unexpected array reducer")
    version, shape, dtype, fortran, buf = state
    if (version != 1 or not isinstance(shape, tuple) or len(shape) not in (2, 3)
            or any(type(x) is not int or x < 1 or x > 1_000_000 for x in shape)
            or not isinstance(dtype, np.dtype) or dtype.kind not in "iu" or dtype.itemsize not in (1, 4)
            or not isinstance(buf, bytes) or len(buf) > UNCOMPRESSED_BYTES):
        raise ValueError("unexpected numeric array state")
    import math
    if len(buf) != math.prod(shape) * dtype.itemsize:
        raise ValueError("array length mismatch")
    return np.frombuffer(buf, dtype=dtype).reshape(shape, order="F" if fortran else "C")


class _PinnedArrayUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) == ("jax._src.array", "_reconstruct_array"):
            return _reconstruct_numpy_only
        if (module, name) in (("numpy._core.multiarray", "_reconstruct"), ("numpy.core.multiarray", "_reconstruct")):
            return np._core.multiarray._reconstruct
        if (module, name) == ("numpy", "ndarray"):
            return np.ndarray
        if (module, name) == ("numpy", "dtype"):
            return np.dtype
        raise pickle.UnpicklingError(f"unsupported global {module}.{name}")


def load_pinned(path):
    # The upstream loader uses an unrestricted pickle on an unpinned URL.
    # This adapter accepts only the exact verified upstream blob and a narrow
    # allowlist of array reducers; arbitrary pickle inputs are not supported.
    data = path.read_bytes()
    if len(data) != DATA_BYTES or hashlib.sha256(data).hexdigest() != DATA_SHA256:
        raise ValueError("upstream dataset digest/length mismatch")
    with bz2.BZ2File(io.BytesIO(data)) as stream:
        raw = stream.read(UNCOMPRESSED_BYTES + 1)
    if len(raw) != UNCOMPRESSED_BYTES:
        raise ValueError("unexpected decompressed size")
    d = _PinnedArrayUnpickler(io.BytesIO(raw)).load()
    shapes = {"goals": ((1_000_000, 5), np.int32), "rules": ((1_000_000, 4, 7), np.uint8),
              "init_tiles": ((1_000_000, 10, 2), np.uint8), "num_rules": ((1_000_000, 1), np.uint8)}
    for key, (shape, dtype) in shapes.items():
        a = d[key]
        if type(a) is not np.ndarray or a.shape != shape or a.dtype != dtype:
            raise ValueError(f"invalid {key}")
    if np.any(d["rules"][:, :, 0] > 11) or np.any(d["goals"][:, 0] > 14):
        raise ValueError("invalid rule or goal code")
    if not np.array_equal((d["rules"][:, :, 0] != 0).sum(axis=1), d["num_rules"][:, 0]):
        raise ValueError("rule count mismatch")
    return d


def directional_indices(rules):
    return np.flatnonzero((rules[:, 0] >= 4) & (rules[:, 0] <= 11))


def choose_worlds(rules):
    # Predeclared dev sample, no task rollout or success used by sampling.
    mask = ((rules[:, :, 0] >= 4) & (rules[:, :, 0] <= 11)).sum(axis=1) >= 2
    eligible = np.flatnonzero(mask)
    if len(eligible) < WORLDS:
        raise ValueError("insufficient eligible worlds")
    return len(eligible), np.random.default_rng(SELECTION_SEED).choice(eligible, WORLDS, replace=False)


def rotate_rules(rules, policy, source_id):
    out = np.array(rules, copy=True)
    indices = directional_indices(out)
    if len(indices) < 2:
        raise ValueError("require at least two directional rules")
    if policy == "unchanged":
        changed = []
    elif policy == "one_directional_rule":
        changed = [int(indices[source_id % len(indices)])]
    elif policy == "all_directional_rules":
        changed = [int(i) for i in indices]
    else:
        raise ValueError("invalid drift policy")
    for i in changed:
        # IDs 4..7: tile-relative direction; 8..11: agent-relative.
        # Rotate direction 90 degrees; preserve rule family, operands,
        # produced tile, evaluation order, padding and active count.
        base = 4 if out[i, 0] < 8 else 8
        out[i, 0] = base + (int(out[i, 0]) - base + 1) % 4
    return out, changed



# Privileged preflight witness only: navigation on the initial full grid.
# The actual environment, not this planner's assumed semantics, validates
# whether a sequence reaches a different public state after rule rotation.
DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
WALKABLE = frozenset((1, 6, 10))
PICKABLE = frozenset((3, 4, 5, 7, 11, 12))


def add(pos, delta):
    return (pos[0] + delta[0], pos[1] + delta[1])


def sub(pos, delta):
    return (pos[0] - delta[0], pos[1] - delta[1])


def in_bounds(grid, pos):
    return 0 <= pos[0] < grid.shape[0] and 0 <= pos[1] < grid.shape[1]


def route(grid, start, accept):
    """BFS over pose using forward and turns; no environment rule oracle."""
    q = deque([(start, ())]); seen = {start}
    while q:
        pose, path = q.popleft()
        y, x, d = pose
        if accept(pose):
            return pose, path
        nxt = add((y, x), DIRECTIONS[d])
        candidates = [(1, (y, x, (d + 1) % 4)), (2, (y, x, (d - 1) % 4))]
        if in_bounds(grid, nxt) and int(grid[nxt][0]) in WALKABLE:
            candidates.insert(0, (0, (*nxt, d)))
        for action, new in candidates:
            if new not in seen:
                seen.add(new)
                q.append((new, path + (action,)))
    return None


def facing(target):
    return lambda pose: add(pose[:2], DIRECTIONS[pose[2]]) == target


def positions_of(grid, tile):
    return [tuple(map(int, p)) for p in np.argwhere(np.all(grid == tile, axis=-1))]


def targeted_plan(grid, position, direction, rule):
    """Try to trigger an original directional rule, not solve the task.
    Uses full hidden initial state and a specific hidden rule; never give
    its plan or state to a normal policy. A static plan may fail if another
    rule changes the grid en route, which is retained as a failed witness.
    """
    start = (*map(int, position), int(direction))
    code = int(rule[0])
    candidates = []
    if 8 <= code <= 11:
        for target in positions_of(grid, rule[1:3]):
            adjacent = sub(target, DIRECTIONS[code - 8])
            got = route(grid, start, lambda p: p[:2] == adjacent)
            if got is not None:
                candidates.append(got[1] + (4,))
    elif 4 <= code <= 7:
        d = DIRECTIONS[code - 4]
        for a in positions_of(grid, rule[1:3]):
            for b in positions_of(grid, rule[3:5]):
                if a == b:
                    continue
                # Place A in the cell on the opposite side of B, or B in
                # the corresponding cell next to A. Preserve rule relation.
                for pickup, dest in ((a, sub(b, d)), (b, add(a, d))):
                    if (not in_bounds(grid, dest) or int(grid[pickup][0]) not in PICKABLE
                            or (dest != pickup and int(grid[dest][0]) != 1)):
                        continue
                    first = route(grid, start, facing(pickup))
                    if first is None:
                        continue
                    after_pick = grid.copy()
                    after_pick[pickup] = (1, 7)
                    second = route(after_pick, first[0], facing(dest))
                    if second is not None:
                        candidates.append(first[1] + (3,) + second[1] + (4,))
    else:
        raise ValueError("not a directional rule")
    return min(candidates, key=lambda path: (len(path), path), default=())

def validate_action(action):
    if type(action) is not int or not 0 <= action < ACTION_COUNT:
        raise ValueError("action must be int 0..5")
    return action


def public_obs(timestep):
    # Native egocentric observation (transparent field of view, not
    # occlusion-aware). No full grid, seed, goal/rule encodings or state.
    obs = np.asarray(timestep.observation)
    if obs.shape != (5, 5, 2):
        raise ValueError("unexpected native observation shape")
    terminal = bool(timestep.last())
    reward = float(timestep.reward)
    return {"observation": obs.tolist(), "reward": reward,
            "done": terminal, "success": terminal and float(timestep.discount) == 0.0 and reward > 0.0}


class Episode:
    """Trusted harness; only serialized public_obs may cross the agent boundary.
    Python object privacy is not a sandbox for adversarial in-process code.
    """
    def __init__(self, env, params, reset, step):
        self._env = env
        self._params = params
        self._reset = reset
        self._step = step
        self._t = None

    def start(self, key):
        self._t = self._reset(self._params, key)
        return public_obs(self._t)

    def act(self, action):
        validate_action(action)
        if self._t is None or bool(self._t.last()):
            raise RuntimeError("no live episode")
        self._t = self._step(self._params, self._t, np.int32(action))
        return public_obs(self._t)


def audit(data):
    import jax
    import jax.numpy as jnp
    import xminigrid
    from xminigrid.types import RuleSet

    eligible, worlds = choose_worlds(data["rules"])
    env, params = xminigrid.make(ENV_NAME, max_steps=STEPS)
    if env.num_actions(params) != ACTION_COUNT or env.observation_shape(params) != (5, 5, 2):
        raise ValueError("unexpected native environment contract")
    # Stack paired params and action sequences. Identical random keys and
    # probes across drift conditions; identical layout is checked, not assumed.
    source, seed_values, arms, goal, rule, tiles, actions, edits, counts = [], [], [], [], [], [], [], [], []
    for source_id_np in worlds:
        i = int(source_id_np)
        for seed in SEEDS:
            key = np.random.SeedSequence([SELECTION_SEED, i, seed])
            probe = np.random.default_rng(key).integers(0, ACTION_COUNT, size=STEPS, dtype=np.int32)
            for arm in POLICIES:
                updated, changed = rotate_rules(data["rules"][i], arm, i)
                source.append(i); seed_values.append(seed); arms.append(arm)
                goal.append(data["goals"][i]); rule.append(updated); tiles.append(data["init_tiles"][i])
                actions.append(probe); edits.append(len(changed)); counts.append(int(data["num_rules"][i, 0]))
    def make_params(g, r, t):
        return params.replace(ruleset=RuleSet(goal=g, rules=r, init_tiles=t))
    def one_reset(g, r, t, seed):
        return env.reset(make_params(g, r, t), jax.random.key(seed))
    def one_step(g, r, t, timestep, action):
        p = make_params(g, r, t)
        return jax.lax.cond(timestep.last(), lambda: timestep, lambda: env.step(p, timestep, action))
    reset_many = jax.jit(jax.vmap(one_reset))
    step_many = jax.jit(jax.vmap(one_step))
    g, r, t = (jnp.asarray(np.stack(x)) for x in (goal, rule, tiles))
    seed_arr = jnp.asarray(seed_values, dtype=jnp.uint32)
    state = reset_many(g, r, t, seed_arr)
    again = reset_many(g, r, t, seed_arr)
    # Exact deterministic reset replay of all actual environment fields.
    def array_equal(a, b):
        if jax.dtypes.issubdtype(a.dtype, jax.dtypes.prng_key):
            return np.array_equal(np.asarray(jax.random.key_data(a)), np.asarray(jax.random.key_data(b)))
        return np.array_equal(np.asarray(a), np.asarray(b))
    eq = all(array_equal(a, b) for a, b in zip(jax.tree_util.tree_leaves(state), jax.tree_util.tree_leaves(again)))
    if not eq:
        raise AssertionError("deterministic reset replay failed")
    grids, positions, dirs = map(np.asarray, (state.state.grid, state.state.agent.position, state.state.agent.direction))
    obs0 = np.asarray(state.observation)
    for k in range(0, len(source), 3):
        for arr in (grids, positions, dirs, np.asarray(state.state.agent.pocket), obs0):
            if not np.array_equal(arr[k], arr[k+1]) or not np.array_equal(arr[k], arr[k+2]):
                raise AssertionError("paired initial layout or observation differs")
    # Real episode interface smoke on one world, separate from measured batch.
    p0 = make_params(g[0], r[0], t[0])
    ep = Episode(env, p0, jax.jit(env.reset), jax.jit(env.step))
    public = ep.start(jax.random.key(SEEDS[0]))
    if set(public) != {"observation", "reward", "done", "success"}:
        raise AssertionError("public boundary fields")
    act = ep.act(int(actions[0][0]))
    if set(act) != set(public):
        raise AssertionError("public boundary fields after action")
    if ep.start(jax.random.key(SEEDS[0])) != public:
        raise AssertionError("reset after action failed")
    del ep, p0, again
    initial = state
    # A second, explicitly privileged probe: derive an attempted trigger
    # plan from the original hidden rule and original full grid, then replay
    # the identical action prefix in all three worlds. No scientific policy
    # or knowledge-transfer comparison uses this information.
    targeted = []
    for k in range(0, len(source), 3):
        i = source[k]
        changed_idx = int(directional_indices(data["rules"][i])[i % len(directional_indices(data["rules"][i]))])
        plan = targeted_plan(grids[k], positions[k], dirs[k], data["rules"][i, changed_idx])
        if len(plan) > STEPS:
            plan = ()
        targeted.extend([plan] * 3)
    targeted_lengths = np.array([len(p) for p in targeted], dtype=np.int32)
    targeted_diff = np.full(len(source), -1, dtype=np.int32)
    targeted_win = np.zeros(len(source), dtype=bool)
    max_len = int(targeted_lengths.max())
    if max_len:
        ta = np.zeros((max_len, len(source)), dtype=np.int32)
        for k, plan in enumerate(targeted):
            ta[:len(plan), k] = plan
        trial = initial
        for step_idx in range(max_len):
            trial = step_many(g, r, t, trial, jnp.asarray(ta[step_idx]))
            obs, reward, done, discount = map(np.asarray, (trial.observation, trial.reward, trial.last(), trial.discount))
            active = targeted_lengths > step_idx
            targeted_win |= active & done & (discount == 0) & (reward > 0)
            for off in (1, 2):
                base = np.arange(0, len(source), 3)
                other = base + off
                changed = (np.any(obs[base] != obs[other], axis=(1,2,3)) | (reward[base] != reward[other]) | (done[base] != done[other]) | (discount[base] != discount[other]))
                new = other[active[other] & changed & (targeted_diff[other] == -1)]
                targeted_diff[new] = step_idx + 1
        # Padded vector lanes after their public prefix are discarded.
    state = initial
    # Fixed open-loop probes diagnose observability, NOT a policy comparison.
    action_arr = jnp.asarray(np.stack(actions).T)
    first_diff = np.full(len(source), -1, dtype=np.int32)
    first_success = np.full(len(source), -1, dtype=np.int32)
    first_end = np.full(len(source), -1, dtype=np.int32)
    for step_idx in range(STEPS):
        state = step_many(g, r, t, state, action_arr[step_idx])
        obs, reward, done, discount = map(np.asarray, (state.observation, state.reward, state.last(), state.discount))
        for off in (1, 2):
            base = np.arange(0, len(source), 3)
            other = base + off
            changed = (np.any(obs[base] != obs[other], axis=(1,2,3)) | (reward[base] != reward[other]) | (done[base] != done[other]) | (discount[base] != discount[other]))
            new = other[changed & (first_diff[other] == -1)]
            first_diff[new] = step_idx + 1
        newly = done & (first_end == -1)
        first_end[newly] = step_idx + 1
        win = newly & (discount == 0) & (reward > 0)
        first_success[win] = step_idx + 1
    if np.any(first_end < 0):
        raise AssertionError("episode cap not respected")
    result = []
    for k in range(len(source)):
        result.append({"source_id":source[k], "reset_seed":seed_values[k], "condition":arms[k],
                       "active_rules":counts[k], "changed_rules":edits[k], "delta_active":edits[k]/counts[k],
                       "first_public_divergence":None if first_diff[k] < 0 else int(first_diff[k]),
                       "success":bool(first_success[k] >= 0), "steps_to_success":None if first_success[k] < 0 else int(first_success[k]),
                       "episode_steps":int(first_end[k]), "probe_actions_supplied":STEPS,
                       "targeted_probe_length":int(targeted_lengths[k]),
                       "targeted_first_public_divergence":None if targeted_diff[k] < 0 else int(targeted_diff[k]),
                       "targeted_success":bool(targeted_win[k])})
    return {"mode":"environment_contract_audit_not_memory_experiment","source_revision":DATA_REV,
            "source_sha256":DATA_SHA256,"source_cases":len(data["rules"]),"eligible_worlds":eligible,
            "worlds":WORLDS,"selection_seed":SELECTION_SEED,"reset_seeds":SEEDS,"max_steps":STEPS,
            "environment":ENV_NAME,"runtime":{"python":platform.python_version(),"numpy":np.__version__,
            "jax":jax.__version__,"xminigrid":"0.9.3","backend":jax.default_backend()},
            "same_initial_layout":True,"deterministic_reset":True,"rows":result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    p = audit(load_pinned(args.dataset))
    args.output.write_text(json.dumps(p, sort_keys=True, separators=(",",":"))+"\n")
    for arm in POLICIES:
        rr = [r for r in p["rows"] if r["condition"] == arm]
        print(arm, "n",len(rr),"public-divergence",sum(r["first_public_divergence"] is not None for r in rr),
              "random-success",sum(r["success"] for r in rr), "targeted-divergence",sum(r["targeted_first_public_divergence"] is not None for r in rr),
              "targeted-plans",sum(r["targeted_probe_length"]>0 for r in rr), "edit-counts",dict(Counter(r["changed_rules"] for r in rr)))


if __name__ == "__main__":
    main()
