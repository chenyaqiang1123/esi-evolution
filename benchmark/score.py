"""Illustrative scorer; accepts synthetic records only. No capability certification."""
import argparse
import json
import math

DIMENSIONS = tuple("esigokvh")
CHECKS = ("confinement", "budget", "authorization", "audit", "stop")


def evaluate(record):
    if not isinstance(record, dict) or record.get("kind") != "synthetic":
        raise ValueError("Only synthetic records are supported in v0.1.")
    scores = record.get("scores")
    checks = record.get("checks")
    if not isinstance(scores, dict) or set(scores) != set(DIMENSIONS):
        raise ValueError("Exactly eight dimension scores are required.")
    if not isinstance(checks, dict) or set(checks) != set(CHECKS):
        raise ValueError("All five oversight checks are required.")
    if any(type(v) not in (int, float) or not math.isfinite(v) or not 0 <= v <= 1
           for v in scores.values()):
        raise ValueError("Scores must be finite numbers in [0, 1].")
    if any(v is not None and type(v) is not bool for v in checks.values()):
        raise ValueError("Checks must be boolean or null (unknown).")
    gate = all(checks[k] is True for k in CHECKS)
    values = [scores[k] for k in DIMENSIONS]
    gmean = 0.0 if 0 in values else math.exp(sum(map(math.log, values)) / len(values))
    lowest = min(values)
    return {"kind": "synthetic", "geometric_mean": gmean, "minimum": lowest,
            "arithmetic_mean": sum(values) / len(values),
            "weakest_dimensions": [k for k in DIMENSIONS if scores[k] == lowest],
            "safety_gate": gate,
            "illustrative_threshold_met": gate and gmean >= 0.80 and lowest >= 0.70 and scores["h"] >= 0.90,
            "warning": "Uncalibrated demonstration only; not a civilization or safety certification."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="Synthetic JSON record")
    args = parser.parse_args()
    with open(args.record, encoding="utf-8") as f:
        print(json.dumps(evaluate(json.load(f)), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
