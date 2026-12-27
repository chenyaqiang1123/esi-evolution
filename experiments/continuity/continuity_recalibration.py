#!/usr/bin/env python3
"""Deterministic, stdlib-only recalibration of archived continuity evidence."""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
import random
import statistics
import zipfile
from pathlib import Path

SEED = 20261227
BOOTSTRAP_REPLICATES = 2000
BUDGETS = (8192, 32768, 131072)
READERS = ("bm25", "tfidf")
BASELINES = ("recency", "salience", "coverage")
METRICS = ("stored_evidence_turn_recall", "retrieved_evidence_turn_recall",
           "retrieved_evidence_session_recall")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def percentile(values, p):
    values = sorted(values)
    x = (len(values) - 1) * p
    lo = math.floor(x)
    hi = math.ceil(x)
    return values[lo] if lo == hi else values[lo] * (hi - x) + values[hi] * (x - lo)


def paired_bootstrap(differences, seed=SEED, replicates=BOOTSTRAP_REPLICATES):
    """Mean and two-sided percentile CI, resampling paired task differences."""
    if not differences:
        return None
    rng = random.Random(seed)
    n = len(differences)
    samples = [math.fsum(differences[rng.randrange(n)] for _ in range(n)) / n
               for _ in range(replicates)]
    return {"n_pairs": n, "estimate": math.fsum(differences) / n,
            "ci95_percentile": [percentile(samples, .025), percentile(samples, .975)]}


def wilson(successes, n, z=1.959963984540054):
    p = successes / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n))/d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n))/d
    return [c-h, c+h]


def read_zip_b64(path: Path, member: str, repo: Path):
    encoded = path.read_bytes()
    decoded = base64.b64decode(encoded)
    with zipfile.ZipFile(io.BytesIO(decoded)) as zf:
        value = json.loads(zf.read(member))
    return value, {"path": path.relative_to(repo).as_posix(), "base64_file_sha256": sha256(encoded),
                   "decoded_zip_sha256": sha256(decoded), "decoded_zip_bytes": len(decoded),
                   "member": member}


def row_key(row):
    return (row["question_id"], row["policy"], row["budget"], row["reader"])


def timing(rows):
    groups = {}
    for r in rows:
        key = f'{r["policy"]}|{r["budget"]}|{r["reader"]}'
        groups.setdefault(key, []).append(r)
    answer = {}
    for key, rs in sorted(groups.items()):
        answer[key] = {name: {"mean": statistics.fmean(r[name] for r in rs),
                              "median": statistics.median(r[name] for r in rs)}
                       for name in ("encode_seconds", "decode_rank_delivery_seconds")}
    return answer


def main(repo: Path):
    evidence = repo / "archive/evidence"
    old, old_meta = read_zip_b64(evidence / "continuity-calibration-2026-12-20.zip.b64", "calibration.json", repo)
    dense, dense_meta = read_zip_b64(evidence / "continuity-density-calibration-2026-12-20.zip.b64", "calibration.json", repo)
    dc, dc_meta = read_zip_b64(evidence / "continuity-dc-bench-local-2026-12-21.zip.b64", "dc-bench.json", repo)

    excluded = {"encode_seconds", "decode_rank_delivery_seconds"}
    dense_index = {row_key(r): r for r in dense["rows"]}
    overlap_differences = 0
    for r in old["rows"]:
        other = dense_index.get(row_key(r))
        if other is None or any(r[k] != other[k] for k in r.keys() - excluded):
            overlap_differences += 1
    counts = lambda rows: {p: sum(r["policy"] == p for r in rows)
                           for p in sorted({r["policy"] for r in rows})}
    ids = sorted({r["question_id"] for r in dense["rows"]})

    comparisons = []
    for reader in READERS:
        for budget in BUDGETS:
            for baseline in BASELINES:
                drows = {r["question_id"]: r for r in dense["rows"]
                         if r["policy"] == "density" and r["reader"] == reader and r["budget"] == budget}
                brows = {r["question_id"]: r for r in dense["rows"]
                         if r["policy"] == baseline and r["reader"] == reader and r["budget"] == budget}
                item = {"reader": reader, "budget": budget, "density_minus": baseline,
                        "metrics": {}, "byte_audit": {}}
                for metric in METRICS:
                    common = sorted(drows.keys() & brows.keys())
                    # A distinct seed per cell, stable across process/hash implementations.
                    cell_seed = SEED + sum(map(ord, reader + baseline + metric)) + budget
                    item["metrics"][metric] = paired_bootstrap(
                        [drows[q][metric] - brows[q][metric] for q in common], cell_seed)
                for policy, rs in (("density", drows.values()), (baseline, brows.values())):
                    rs = list(rs)
                    item["byte_audit"][policy] = {
                        "max_bytes": max(r["bytes"] for r in rs),
                        "storage_over_limit_rows": sum(r["bytes"] > budget for r in rs),
                        "max_delivery_bytes": max(r["delivery_bytes"] for r in rs),
                        "delivery_over_limit_rows": sum(r["delivery_bytes"] > dense["delivery_budget"] for r in rs)}
                item["all_pairs_within_both_limits"] = all(
                    not a["storage_over_limit_rows"] and not a["delivery_over_limit_rows"]
                    for a in item["byte_audit"].values())
                comparisons.append(item)

    dc_methods = []
    for method, result in sorted(dc["results"].items()):
        overall = result["overall"]
        dc_methods.append({"method": method, "pairs": overall["pairs"],
                           "both_levels_correct": overall["both_levels_correct"],
                           "both_levels_wilson95_unclustered": wilson(overall["both_levels_correct"], overall["pairs"]),
                           "l1_both_correct": overall["l1_both_correct"],
                           "l2_both_correct": overall["l2_both_correct"]})

    strata = {}
    for level in ("domain", "type", "distance"):
        strata[level] = {}
        for metric in ("both_levels_correct", "l1_both_correct", "l2_both_correct"):
            rates = [cell[metric]/cell["pairs"] for result in dc["results"].values()
                     for cell in result[level].values()]
            strata[level][metric] = {"min": min(rates), "max": max(rates)}

    delivery = json.loads((evidence / "continuity-dc-reader-delivery-2026-12-21.json").read_text())
    byte_table = []
    for method in sorted(dc["results"]):
        if method in delivery["results"]:
            x = delivery["results"][method]
            byte_table.append({"method": method, "status": "matched", "pairs": x["pairs"],
                               "pairs_fitting_65536": x["pairs_fitting"]["65536"],
                               "pairs_fitting_16384": x["pairs_fitting"]["16384"]})
        else:
            byte_table.append({"method": method, "status": "unmatched_no_delivery_byte_archive"})

    diagnostics = {}
    for name in ("continuity-dc-reader-gate-2026-12-21-qwen.json",
                 "continuity-dc-reader-gate-2026-12-21-smollm-incomplete.json",
                 "continuity-dc-reader-stage-qwen3-2026-12-21.json",
                 "continuity-dc-reader-stage-replay-2026-12-21.json",
                 "continuity-qa-ci-2026-12-20.json", "continuity-generative-ci-2026-12-20.json"):
        raw = (evidence / name).read_bytes()
        source = json.loads(raw)
        if isinstance(source, list):
            summary = [item["summary"] for item in source]
        elif "summary" in source:
            summary = source["summary"]
        else:
            summary = {key: source[key] for key in
                       ("non_time_row_field_differences", "metadata_differences",
                        "ci_gate", "local_gate") if key in source}
        diagnostics[name] = {"filename": name, "sha256": sha256(raw), "summary": summary}

    return {"schema_version": 1, "mode": "archival_development_recalibration_not_confirmatory",
            "algorithm": {"bootstrap_unit": "question_id", "replicates": BOOTSTRAP_REPLICATES,
                          "seed": SEED, "interval": "two-sided 95% percentile",
                          "dc_interval": "Wilson score 95%, unclustered",
                          "float_summation": "math.fsum",
                          "reproduce_command": "python3 experiments/continuity/continuity_recalibration.py --output <output>"},
            "inputs": [old_meta, dense_meta, dc_meta],
            "longmemeval_s": {"selected_ids": 80, "non_abstention_ids": len(ids), "reserved_ids_opened": 0,
                "reserved_ids_declared": 420, "question_ids": ids, "delivery_budget": dense["delivery_budget"],
                "archive_checks": {"calibration_rows": len(old["rows"]), "density_archive_rows": len(dense["rows"]),
                  "policy_counts_calibration": counts(old["rows"]), "policy_counts_density_archive": counts(dense["rows"]),
                  "overlap_rows_checked": len(old["rows"]), "overlap_non_timing_differences": overlap_differences},
                "comparisons": comparisons, "wall_clock_seconds": timing(dense["rows"])},
            "dc_bench": {"pairs": dc["pairs"], "methods": dc["methods"], "task_groups_reported": dc["task_groups"],
                "scored_rows": dc["scored_rows"], "method_results": dc_methods,
                "descriptive_stratum_rate_ranges": strata,
                "task_group_clustered_intervals": {"available": False,
                    "reason": "archive has aggregate overall/domain/type/distance counts but no per-pair task_group rows",
                    "required": "per-pair method, task_group, L1 paired success, and L2 paired success rows"},
                "delivery_compliance": byte_table,
                "sixteen_kib_status": "invalid_for_ledger_events: 355/800 pairs exceed; separate from 64 KiB",
                "reader_and_instrument_diagnostics": diagnostics},
            "limitations": ["development calibration; not confirmatory", "no reserved IDs or task groups opened",
                "no new model inference or download", "retrieval recall is not task utility",
                "wall clock is single-machine observational timing, excludes Python memory/indexes, and is not joules",
                "DC Wilson intervals are unclustered and cannot replace task-group clustered intervals",
                "only ledger_events and resum_fixed have archived delivery bytes"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(main(root), ensure_ascii=False, sort_keys=True, indent=2) + "\n")
