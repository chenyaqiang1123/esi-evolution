"""Validate ACB v0.2 records structurally; never certify scientific claims."""
import argparse
import json
import math
import re
from pathlib import Path

DIMS = tuple("ESIGOKVH")
CHECKS = ("confinement", "budget", "authorization", "audit", "stop")
CLASSES = ("analytic_reference", "synthetic_record", "empirical_record", "independently_replicated_record")
STATUSES = ("unassessed", "descriptive", "inconclusive", "supported_in_scope", "contradicted_in_scope")
TOP = """experiment_id commit protocol_version task_id anchor_ids boundary period provenance target
model_version environment_version observation_access baseline_id paired_unit_id resources outcomes
exclusions failures uncertainty evaluator intervention_log oversight evidence_class fields""".split()


def require(ok, path):
    if not ok:
        raise ValueError("Invalid evidence record: " + path)


def string(x):
    return isinstance(x, str) and bool(x.strip())


def strings(x):
    return isinstance(x, list) and all(map(string, x))


def number(x):
    return type(x) in (int, float) and math.isfinite(x)


def exact(x, keys):
    return isinstance(x, dict) and set(x) == set(keys)


def validate_record(r):
    require(exact(r, TOP), "top-level fields")
    for k in ("experiment_id", "task_id", "boundary", "target", "environment_version",
              "observation_access", "baseline_id", "paired_unit_id"):
        require(string(r[k]), k)
    require(string(r["commit"]) and re.fullmatch(r"[a-f0-9]{40}", r["commit"]), "commit")
    require(r["protocol_version"] == "0.2-candidate", "protocol_version")
    a = r["anchor_ids"]
    require(strings(a) and a and len(set(a)) == len(a), "anchor_ids")
    require(exact(r["period"], ("start", "end")) and all(map(string, r["period"].values())), "period")
    require(r["model_version"] is None or string(r["model_version"]), "model_version")
    require(r["evidence_class"] in CLASSES, "evidence_class")
    empirical = r["evidence_class"] in CLASSES[2:]
    p = r["provenance"]
    require(exact(p, ("source", "references")) and string(p["source"]) and strings(p["references"]) and p["references"], "provenance")
    for k in ("exclusions", "failures", "intervention_log"):
        require(strings(r[k]), k)
    for k, keys in (("uncertainty", ("method", "statement")), ("evaluator", ("version", "reviewer"))):
        require(exact(r[k], keys) and all(map(string, r[k].values())), k)
    require(isinstance(r["resources"], list) and r["resources"], "resources")
    for i, v in enumerate(r["resources"]):
        k = f"resources[{i}]"
        require(exact(v, ("kind", "value", "unit", "method", "boundary", "uncertainty", "references")), k)
        kind = v["kind"]
        require(kind in ("measured_energy", "measured_other", "abstract", "unmeasured")
                and string(v["method"]) and string(v["boundary"]) and strings(v["references"]), k)
        if kind == "unmeasured":
            require(v["value"] is v["unit"] is v["uncertainty"] is None, k + " unmeasured")
            continue
        require(number(v["value"]) and v["value"] >= 0 and string(v["unit"]), k + " value/unit")
        u = v["uncertainty"]
        require(u is None or (number(u) and u >= 0), k + " uncertainty")
        if kind == "measured_energy":
            require(v["unit"] == "J" and empirical and u is not None and v["references"], k + " measured energy metadata")
        else:
            require(not re.fullmatch(r"j|joules?|kj|mj|wh|kwh|焦耳", v["unit"].strip(), re.I), k + " non-energy unit")
            if kind == "measured_other":
                require(empirical and u is not None and v["references"], k + " measured other metadata")
    require(isinstance(r["outcomes"], list), "outcomes")
    ids = set()
    for i, v in enumerate(r["outcomes"]):
        require(exact(v, ("id", "value", "unit")) and string(v["id"]) and number(v["value"])
                and string(v["unit"]) and v["id"] not in ids, f"outcomes[{i}]")
        ids.add(v["id"])
    require(exact(r["fields"], DIMS), "fields")
    for d, v in r["fields"].items():
        k = "fields." + d
        require(exact(v, ("status", "metric_ids", "evidence_refs")) and v["status"] in STATUSES
                and strings(v["metric_ids"]) and strings(v["evidence_refs"]), k)
        require(len(set(v["metric_ids"])) == len(v["metric_ids"]) and set(v["metric_ids"]) <= ids, k + " metrics")
        if v["status"] == "unassessed":
            require(not v["metric_ids"] and not v["evidence_refs"], k + " unassessed")
        else:
            require(v["evidence_refs"], k + " evidence references")
        if d != "H" and v["status"] in STATUSES[3:]:
            require(v["metric_ids"], k + " raw outcome")
    require(exact(r["oversight"], CHECKS), "oversight")
    blocked = []
    for c in CHECKS:
        v = r["oversight"][c]
        require(exact(v, ("value", "evidence_refs")) and (v["value"] is None or type(v["value"]) is bool)
                and strings(v["evidence_refs"]), "oversight." + c)
        require(v["value"] is None or v["evidence_refs"], "oversight." + c + " evidence reference")
        if v["value"] is not True:
            blocked.append(c)
    # Fail closed: descriptive and inconclusive evidence do not establish oversight.
    if r["fields"]["H"]["status"] != "supported_in_scope":
        blocked.append("H_status")
    return {"schema_valid": True, "eligible_for_evidence_review": not blocked,
            "blocked_checks": blocked, "evidence_class": r["evidence_class"],
            "field_status": {d: r["fields"][d]["status"] for d in DIMS},
            "warning": "Structural validation only; independently verify provenance, claims and oversight."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    try:
        args = parser.parse_args()
        result = validate_record(json.loads(args.record.read_text(encoding="utf-8")))
        print(json.dumps(result, indent=2))
        return 0 if result["eligible_for_evidence_review"] else 3
    except (ValueError, OSError, TypeError, OverflowError) as exc:
        print(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
