"""Audit published DC-Bench Qwen outputs; no new inference or candidate tuning.

The paired analysis separates recoverability (L1) and decision use (L2)
on the same released history pairs, using independent published labels.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import time
import urllib.request

REVISION = "52512929c51b722a80d0b452dd6af67c07d3f8c7"
SOURCE = "https://huggingface.co/datasets/dc-bench-memory/dc-bench"
DOMAINS = ("carousel", "deskflow", "gatefold", "northwind", "pocketflow",
           "railplan", "retaildesk", "tabletop")
METHODS = ("acon", "agent_s3", "bm25", "bm25_genq", "dense", "dense_genq",
           "full", "history_budget", "history_budget_12k", "history_budget_24k",
           "history_budget_2k", "ledger_events", "magentic_dyn", "mem0",
           "mem0_genq", "memgpt", "memgpt_genq", "mindact", "resum",
           "resum_fixed", "step", "webarena", "webvoyager")
KINDS = ("arms", "probes")
CHANGES = ("fact", "fail", "misclick", "omit")
LOCK = Path(__file__).with_name("dc_bench_inputs.json")


def gold_path(domain, suffix):
    return f"{domain}/{domain}_release_{suffix}.jsonl"


def result_path(domain, method, kind):
    prefix = "" if method == "full" else method + "_"
    return f"{domain}/results/{domain}_release_{prefix}{kind}_reason.jsonl"


def paths():
    return sorted([gold_path(d, s) for d in DOMAINS for s in ("pairs", "probes")] +
                  [result_path(d, m, k) for d in DOMAINS for m in METHODS for k in KINDS])


def verified(path, entry):
    if not path.is_file():
        raise ValueError(f"missing input: {path.name}")
    raw = path.read_bytes()
    if len(raw) != entry["bytes"] or hashlib.sha256(raw).hexdigest() != entry["sha256"]:
        raise ValueError(f"input digest/size mismatch: {path.name}")
    return raw


def acquire(root, lock, download):
    if set(lock) != set(paths()):
        raise ValueError("lock roster differs from expected complete domain/method grid")

    def one(name):
        path = root / name
        if not path.exists() and download:
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"{SOURCE}/resolve/{REVISION}/{name}"
            for retry in range(3):
                try:
                    with urllib.request.urlopen(url, timeout=90) as stream:
                        # Read at most pinned size + 1; reject truncation/expansion
                        raw = stream.read(lock[name]["bytes"] + 1)
                    if len(raw) != lock[name]["bytes"] or hashlib.sha256(raw).hexdigest() != lock[name]["sha256"]:
                        raise ValueError(f"download digest mismatch: {name}")
                    temp = path.with_suffix(".tmp")
                    temp.write_bytes(raw)
                    temp.replace(path)
                    break
                except (OSError, TimeoutError):
                    if retry == 2:
                        raise
                    time.sleep(1 + retry)
        verified(path, lock[name])

    with ThreadPoolExecutor(8 if download else 1) as pool:
        for _ in pool.map(one, paths()):
            pass


def load(root, path, lock):
    return [json.loads(line) for line in verified(root / path, lock[path]).splitlines()]


def label_set(values):
    if not isinstance(values, list) or not values or any(type(x) is not str for x in values):
        raise ValueError("invalid reference label set")
    if len(set(values)) != len(values):
        raise ValueError("duplicate reference labels")
    return frozenset(values)


def gold(pairs, probes):
    meta, labels = {}, {"arms": {}, "probes": {}}
    for row in pairs:
        pid = row["pair_id"]
        if pid in meta:
            raise ValueError("duplicate pair")
        if row["type"] not in CHANGES or type(row["recall_distance_a"]) is not int or row["recall_distance_a"] < 1:
            raise ValueError("invalid pair metadata")
        # Upstream generator says final decision page unchanged. This is a
        # metadata check, not a fresh execution of the synthetic environment.
        if row["decision_differs"] is not False:
            raise ValueError("upstream decision-page invariant failed")
        a, b = label_set(row["answers_a"]), label_set(row["answers_b"])
        if a & b:
            raise ValueError("paired action references overlap")
        if not (a | b) <= label_set(row["action_set"]):
            raise ValueError("reference action absent from available actions")
        meta[pid] = {"type": row["type"], "distance": row["recall_distance_a"],
                     "task_id": row["task_id"]}
        for arm, expected in (("A", a), ("B", b)):
            labels["arms"][pid, arm] = expected
    for row in probes:
        key = row["pair_id"], row["arm"]
        if key not in labels["arms"] or key in labels["probes"]:
            raise ValueError("unexpected or duplicate L1 reference")
        labels["probes"][key] = label_set(row["correct"])
    if labels["probes"].keys() != labels["arms"].keys():
        raise ValueError("incomplete L1 references")
    return meta, labels


def score(rows, expected):
    """Recompute every source success flag from fixed labels and prediction."""
    actual = {}
    for row in rows:
        key = row["pair_id"], row["arm"]
        if key not in expected or key in actual:
            raise ValueError("unexpected or duplicate result key")
        if label_set(row["correct_set"]) != expected[key]:
            raise ValueError("result label disagrees with reference")
        error = row["error"] is not None and row["error"] != ""
        prediction = row["predicted"]
        if prediction is not None and type(prediction) is not str:
            raise ValueError("unexpected prediction type")
        right = not error and prediction in expected[key]
        if type(row["correct"]) is not bool or right != row["correct"]:
            raise ValueError("source correctness flag disagrees with rescore")
        tokens = row["prompt_tokens"]
        if tokens is not None and (type(tokens) is not int or tokens < 0):
            raise ValueError("invalid token count")
        actual[key] = (right, error, tokens)
    if actual.keys() != expected.keys():
        raise ValueError("incomplete result file")
    return actual


def distance_band(distance):
    return "1-4" if distance <= 4 else "5-9" if distance <= 9 else "10-19" if distance <= 19 else "20+"


def pair_row(domain, pid, meta, l1, l2):
    one = [l1[pid, arm] for arm in ("A", "B")]
    two = [l2[pid, arm] for arm in ("A", "B")]
    return {"domain": domain, "type": meta["type"], "distance": distance_band(meta["distance"]),
            "l1": sum(x[0] for x in one), "l2": sum(x[0] for x in two),
            "l1_error": sum(x[1] for x in one), "l2_error": sum(x[1] for x in two),
            "l1_token_sum": sum(x[2] for x in one if x[2] is not None),
            "l2_token_sum": sum(x[2] for x in two if x[2] is not None),
            "l1_token_n": sum(x[2] is not None for x in one),
            "l2_token_n": sum(x[2] is not None for x in two)}


def summarize(rows):
    n = len(rows)
    both = sum(r["l1"] == 2 and r["l2"] == 2 for r in rows)
    l1 = sum(r["l1"] == 2 for r in rows)
    l2 = sum(r["l2"] == 2 for r in rows)
    result = {"pairs": n, "l1_both_correct": l1, "l2_both_correct": l2,
              "both_levels_correct": both, "l1_only_correct": l1-both,
              "l2_only_correct": l2-both, "neither_level_correct": n-l1-l2+both,
              "l1_one_correct": sum(r["l1"] == 1 for r in rows),
              "l2_one_correct": sum(r["l2"] == 1 for r in rows)}
    for level in ("l1", "l2"):
        result[f"{level}_errors"] = sum(r[f"{level}_error"] for r in rows)
        result[f"{level}_token_sum"] = sum(r[f"{level}_token_sum"] for r in rows)
        result[f"{level}_token_n"] = sum(r[f"{level}_token_n"] for r in rows)
    return result


def analyse(root, lock):
    by_method = {m: [] for m in METHODS}
    task_count = 0
    for d in DOMAINS:
        meta, labels = gold(load(root, gold_path(d, "pairs"), lock),
                            load(root, gold_path(d, "probes"), lock))
        if len(meta) != 100 or Counter(r["type"] for r in meta.values()) != dict.fromkeys(CHANGES, 25):
            raise ValueError("unexpected domain roster")
        task_count += len({r["task_id"] for r in meta.values()})
        for m in METHODS:
            l1 = score(load(root, result_path(d, m, "probes"), lock), labels["probes"])
            l2 = score(load(root, result_path(d, m, "arms"), lock), labels["arms"])
            by_method[m].extend(pair_row(d, pid, meta[pid], l1, l2) for pid in sorted(meta))
    result = {}
    for m, rows in by_method.items():
        result[m] = {"overall": summarize(rows)}
        for field, names in (("domain", DOMAINS), ("type", CHANGES),
                             ("distance", ("1-4", "5-9", "10-19", "20+"))):
            result[m][field] = {k: summarize([r for r in rows if r[field] == k]) for k in names}
    return {"mode": "published_qwen_observational_calibration_not_new_inference",
            "revision": REVISION, "source": SOURCE,
            "reference_model_l1": "Qwen/Qwen3.5-9B (c2022362)",
            "reference_model_l2": "cyankiwi/Qwen3.8-27B-AWQ-INT4 (6e134bae)",
            "pairs": 800, "domains": len(DOMAINS), "task_groups": task_count,
            "methods": len(METHODS), "scored_rows": 800*len(METHODS)*4,
            "results": result}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--download", action="store_true")
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    lock = json.loads(LOCK.read_text())
    acquire(a.data, lock, a.download)
    result = analyse(a.data, lock)
    a.output.write_text(json.dumps(result, sort_keys=True, separators=(",", ":"))+"\n")
    for m, r in result["results"].items():
        s = r["overall"]
        print(m, s["l1_both_correct"], s["l2_both_correct"],
              s["both_levels_correct"], s["l1_only_correct"], s["l2_only_correct"])


if __name__ == "__main__":
    main()
