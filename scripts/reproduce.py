"""Replay nine fixed mathematical reference scripts and compare archived outputs."""
import json
import math
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = (
    "rfc001-exact", "rfc001-oscillator", "rfc001-rlc",
    "rfc001-adaptation", "rfc001-information-efficiency",
    "rfc003-collective-evidence", "rfc003-knowledge-continuity",
    "rfc003-cumulative-composition", "rfc004-dynamics",
)

def reject_constant(value):
    raise ValueError("Non-finite JSON constant: " + value)

def load(text):
    return json.loads(text, parse_constant=reject_constant)

def compare(actual, expected, path="$"):
    if type(actual) is dict and type(expected) is dict:
        if actual.keys() != expected.keys():
            raise AssertionError(f"{path}: object keys differ")
        for key in expected:
            compare(actual[key], expected[key], f"{path}.{key}")
    elif type(actual) is list and type(expected) is list:
        if len(actual) != len(expected):
            raise AssertionError(f"{path}: array lengths differ")
        for i, (a, b) in enumerate(zip(actual, expected)):
            compare(a, b, f"{path}[{i}]")
    elif type(actual) in (int, float) and type(expected) in (int, float):
        if not math.isfinite(actual) or not math.isfinite(expected):
            raise AssertionError(f"{path}: non-finite value")
        if type(actual) is int and type(expected) is int:
            ok = actual == expected
        else:
            ok = math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12)
        if not ok:
            raise AssertionError(f"{path}: {actual!r} != {expected!r}")
    elif type(actual) is not type(expected) or actual != expected:
        raise AssertionError(f"{path}: {actual!r} != {expected!r}")

def main():
    for name in EXPERIMENTS:
        script = ROOT / "experiments" / (name + ".mjs")
        snapshot = script.with_name(name + "-results.json")
        expected = load(snapshot.read_text(encoding="utf-8"))
        completed = subprocess.run(
            ["node", str(script)], cwd=ROOT, capture_output=True,
            text=True, check=True, timeout=120,
        )
        compare(load(completed.stdout), expected, name)
        print("PASS", name)
    print(f"{len(EXPERIMENTS)}/{len(EXPERIMENTS)} reference scripts matched")

if __name__ == "__main__":
    main()
