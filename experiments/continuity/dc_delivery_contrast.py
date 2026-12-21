"""Replay published DC-Bench decisions under frozen development payload limits."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import random
import urllib.request

from . import dc_bench_calibration as src
from . import dc_reader_gate as gate

LEDGER, RESUM = gate.DELIVERY_METHODS
PRIMARY = 16384
PLAN = "f4aef6d3adcd452bc04f0695fe404b43cea45b07"
LOCKS = {
    src.LOCK: "4a9941ce8042a780b4841e4cf7a0a29721b549ec2adcc7f2456386ea5eea04a1",
    gate.INPUT_LOCK: "eb9dfa5cd26cf7d29811940f007066621d4259908a7ad647e2cecbcaeba5fecb",
    gate.DELIVERY_LOCK: "4d730ad2cec541c011ca63ac1fbc12127d1c4ae0449b5b3d61fd0a67e4cb07dd",
}


def inputs(root, download):
    lock = {}
    for path, expected in LOCKS.items():
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError("unexpected input lock")
        lock.update(json.loads(raw))
    names = [src.gold_path(d, k) for d in src.DOMAINS for k in
             ("pairs", "probes", "blind", "oracle", "ledger_events_arms", "resum_fixed_arms")]
    names += [src.result_path(d, m, k) for d in src.DOMAINS
              for m in gate.DELIVERY_METHODS for k in src.KINDS]

    def check(name):
        path = root / name
        spec = lock[name]
        if download and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"{src.SOURCE}/resolve/{src.REVISION}/{name}", timeout=90) as f:
                raw = f.read(spec["bytes"] + 1)
            if len(raw) != spec["bytes"] or hashlib.sha256(raw).hexdigest() != spec["sha256"]:
                raise ValueError("bad input download")
            path.write_bytes(raw)
        src.verified(path, spec)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(check, names))
    return {n: lock[n] for n in names}


def outcomes(root, download=False):
    lock = inputs(root, download)
    roster, _ = gate.load(root)
    if sum(d["development_groups"] for d in roster) != 71:
        raise ValueError("unexpected split")
    gate.audit_delivery(root)
    rows = []
    for d in src.DOMAINS:
        pairs = src.load(root, src.gold_path(d, "pairs"), lock)
        probes = src.load(root, src.gold_path(d, "probes"), lock)
        meta, labels = src.gold(pairs, probes)
        eligible = {pid: dict(domain=d, task=x["task_id"]) for pid, x in meta.items()
                    if gate.dev_group(d, x["task_id"])}
        for m in gate.DELIVERY_METHODS:
            payloads = src.load(root, src.gold_path(d, m + "_arms"), lock)
            arm_rows = src.load(root, src.result_path(d, m, "arms"), lock)
            probe_rows = src.load(root, src.result_path(d, m, "probes"), lock)
            for records, suffix in ((payloads, ""), (arm_rows, ""), (probes, "P"), (probe_rows, "P")):
                if any(x["arm_id"] != x["pair_id"] + x["arm"] + suffix for x in records):
                    raise ValueError("arm identity mismatch")
            l1 = src.score(probe_rows, labels["probes"])
            l2 = src.score(arm_rows, labels["arms"])
            refs = {(x["pair_id"], x["arm"]): x for x in payloads}
            pred = {(x["pair_id"], x["arm"]): x["predicted"] for x in arm_rows}
            for pid, row in eligible.items():
                keys = [(pid, "A"), (pid, "B")]
                states = [refs[k]["state"].encode("utf-8") for k in keys]
                valid = [not l2[k][1] and pred[k] in refs[k]["action_set"] for k in keys]
                right = [l2[k][0] for k in keys]
                row[m] = dict(size=list(map(len, states)), identical=states[0] == states[1],
                              recovered=all(l1[k][0] for k in keys), right=right,
                              invalid=valid.count(False), probe_errors=sum(l1[k][1] for k in keys),
                              behavior=classify(valid, [pred[k] for k in keys], right))
        rows.extend(eligible[k] for k in sorted(eligible))
    if len({(x["domain"], x["task"]) for x in rows}) != 71:
        raise ValueError("missing development task")
    return rows, lock


def classify(valid, predictions, right):
    if not all(valid):
        return "invalid"
    if predictions[0] == predictions[1]:
        if all(right):
            raise ValueError("disjoint gold sets cannot share a correct action")
        return "unchanged"
    return "changed_both_right" if all(right) else "changed_other"


def describe(rows, m):
    records = [x[m] for x in rows]
    recovered = [r for r in records if r["recovered"]]
    def counts(subset):
        c = Counter(r["behavior"] for r in subset)
        return {k: c[k] for k in ("invalid", "unchanged", "changed_both_right", "changed_other")}
    return dict(pairs=len(records), l1_recovered=len(recovered),
                identical_state_pairs=sum(r["identical"] for r in records),
                state_bytes=sum(sum(r["size"]) for r in records),
                invalid_action_arms=sum(r["invalid"] for r in records),
                probe_error_arms=sum(r["probe_errors"] for r in records),
                all_actions=counts(records), actions_when_l1_recovered=counts(recovered))


def admit(row, m, cap):
    return max(row[m]["size"]) <= cap


def success(row, m, cap):
    return admit(row, m, cap) and all(row[m]["right"])


def paired(values):
    wins = sum(a and not b for a, b in values)
    losses = sum(b and not a for a, b in values)
    both = sum(a and b for a, b in values)
    return dict(n=len(values), left_only=wins, right_only=losses, both=both,
                neither=len(values)-wins-losses-both, left=wins+both, right=losses+both,
                net_pairs=wins-losses)


def contrast(rows, cap):
    def compare(items):
        return paired([(success(x, LEDGER, cap), success(x, RESUM, cap)) for x in items])
    common = [x for x in rows if all(admit(x, m, cap) for m in gate.DELIVERY_METHODS)]
    coverage = {m: dict(fitting_pairs=sum(admit(x, m, cap) for x in rows),
                        lost_successes=sum(all(x[m]["right"]) and not admit(x, m, cap) for x in rows))
                for m in gate.DELIVERY_METHODS}
    return dict(all_pairs=compare(rows), both_fit=compare(common), coverage=coverage)


def fallback(rows):
    used = Counter({LEDGER: 0, RESUM: 0, "abstain": 0})
    values = []
    delivered = mixed = 0
    for x in rows:
        choices = [next((m for m in (LEDGER, RESUM) if x[m]["size"][a] <= PRIMARY), "abstain")
                   for a in (0, 1)]
        mixed += choices[0] != choices[1]
        used.update(choices)
        delivered += sum(x[m]["size"][a] for a, m in enumerate(choices) if m != "abstain")
        values.append((all(m != "abstain" and x[m]["right"][a] for a, m in enumerate(choices)),
                       success(x, RESUM, PRIMARY)))
    return dict(vs_resum=paired(values), source_arms=dict(used), mixed_pairs=mixed, delivered_bytes=delivered)


def cluster_totals(rows):
    groups = {d: defaultdict(list) for d in src.DOMAINS}
    for x in rows:
        groups[x["domain"]][x["task"]].append(
            int(success(x, LEDGER, PRIMARY)) - int(success(x, RESUM, PRIMARY)))
    return [[(sum(v), len(v)) for _, v in sorted(g.items())] for g in groups.values()]


def interval(strata, seed=20261221):
    rng = random.Random(seed)
    draws = []
    for _ in range(10000):
        diff = total = 0
        for stratum in strata:
            for _ in range(len(stratum)):
                delta, n = rng.choice(stratum)
                diff += delta
                total += n
        draws.append(100 * diff / total)
    draws.sort()
    return draws[249], draws[9749]


def exact_interval(strata):
    """Post hoc check of the finite bootstrap law, with integer path counts."""
    distribution = {(0, 0): 1}
    total = 1
    for groups in strata:
        if not groups or any(n < 1 or abs(net) > n for net, n in groups):
            raise ValueError("invalid stratum")
        # Repeated task totals have multiplicity. Draw as many groups as
        # observed within this domain and retain each varying pair count.
        options = Counter(groups)
        for _ in groups:
            nxt = defaultdict(int)
            for (a, b), weight in distribution.items():
                for (diff, size), multiplicity in options.items():
                    nxt[a + diff, b + size] += weight * multiplicity
            distribution = nxt
            total *= len(groups)
    if sum(distribution.values()) != total:
        raise ArithmeticError("resampling mass changed")
    values = sorted((Fraction(100 * a, b), w) for (a, b), w in distribution.items())
    cumulative = 0
    endpoints = []
    for value, weight in values:
        for q in (1, 39):
            if cumulative * 40 < q * total <= (cumulative + weight) * 40:
                endpoints.append(str(value))
        cumulative += weight
    return dict(percentile_pp_fractions=endpoints,
                mass_delta_ge_5pp=round(sum(w for v, w in values if v >= 5) / total, 10))


def decide(delta, lo, hi):
    if delta >= 5 and lo > 0:
        return "supported"
    return "contradicted" if hi < 5 else "undecided"


def analyse(root, download=False):
    rows, lock = outcomes(root, download)
    caps = {str(n): contrast(rows, n) for n in gate.CAPS}
    ref = paired([(all(x[LEDGER]["right"]), all(x[RESUM]["right"])) for x in rows])
    p = caps[str(PRIMARY)]["all_pairs"]
    delta = 100 * p["net_pairs"] / len(rows)
    strata = cluster_totals(rows)
    lo, hi = interval(strata)
    return dict(plan=PLAN, revision=src.REVISION, source=src.SOURCE, files=len(lock),
                input_bytes=sum(x["bytes"] for x in lock.values()), development_groups=71,
                mode="development_published_output_replay", left=LEDGER, right=RESUM,
                unlimited=ref, caps=caps, primary_bytes=PRIMARY,
                primary_delta_pp=round(delta, 6), sensitivity_pp=[round(lo, 6), round(hi, 6)],
                hypothesis=decide(delta, lo, hi), fallback=fallback(rows),
                posthoc_exact=exact_interval(strata),
                posthoc_upper_by_seed={str(k): round(interval(strata, k)[1], 6)
                                       for k in range(20261221, 20261231)},
                behavior={m: describe(rows, m) for m in gate.DELIVERY_METHODS},
                domains={d: contrast([x for x in rows if x["domain"] == d], PRIMARY)
                         for d in src.DOMAINS})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = analyse(args.data, args.download)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
