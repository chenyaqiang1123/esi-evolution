"""Replay existing fixed EXP-001 studies, not new experiments.
Compare all archived row values using canonical JSON hashes. Never overwrite references.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPERIMENTS = (
    ("notes", 480, "3d60de89889cb4a9723310e44beedfd4a3a82f3e1e0f7a6b23cf620a6b453a54"),
    ("note_precision", 2400, "ed9b5148a716bb009e176ac8ce1e76efbe7a5ddb1a425b95e29715217e97d7b2"),
    ("portability", 360, "64fea189ed77b8d2ef20a0f80cd89b56efa12305ce45a10210d6c478ef54a9f5"),
    ("semantics", 24, "c525685cc97118432fbe5a9f007309f077a3c0b72f5e4b7add40d958c4e5f4b9"),
)
SOURCE_COMMIT = "d29f1e5e7203e8826cb9c41ba3003e43dc0b9d34"
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")


def digest_rows(rows):
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",",":"),
                                    allow_nan=False).encode()).hexdigest()


def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--proofwriter", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    results = {}
    for name, n, expected in EXPERIMENTS:
        try:
            path = ROOT / "experiments" / f"exp001_{name}.py"
            target = out / f"{name}.json"
            cmd = [sys.executable, str(path)]
            if name == "portability":
                cmd += ["--output", str(target)]
            completed = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True,
                                       text=True, timeout=480, check=True)
            if name != "portability":
                target.write_text(completed.stdout, encoding="utf-8")
            data = json.loads(target.read_text(encoding="utf-8"))
            got = digest_rows(data["rows"])
            results[name] = {"expected_rows":n, "rows":len(data["rows"]),
                             "expected_sha256":expected, "actual_sha256":got,
                             "source_blob":git_blob(path), "runtime":data.get("runtime"),
                             "exact_rows":len(data["rows"])==n and got==expected}
        except Exception as exc:
            results[name] = {"exact_rows":False,"error":str(exc)}
    try:
        ref = json.loads((ROOT/"experiments/exp001_proofwriter_audit_results.json").read_text())
        for split, expected in ref["source_blobs"].items():
            if git_blob(args.proofwriter/f"{split}.json") != expected:
                raise ValueError(f"Upstream source blob mismatch: {split}")
        done = subprocess.run(["node",str(ROOT/"experiments/exp001_proofwriter_audit.mjs"),
                               str(args.proofwriter.resolve())],cwd=ROOT,env=ENV,
                              capture_output=True,text=True,timeout=120,check=True)
        got = json.loads(done.stdout)
        (out/"proofwriter.json").write_text(done.stdout,encoding="utf-8")
        expected = {k:v for k,v in ref.items() if k not in ("source","source_blobs")}
        results["proofwriter"] = {"source_commit":SOURCE_COMMIT,
                                 "records":got["pooled"]["n"],"exact_rows":got==expected}
    except Exception as exc:
        results["proofwriter"] = {"exact_rows":False,"error":str(exc)}
    (out/"replay-report.json").write_text(json.dumps(results,indent=2,allow_nan=False)+"\n")
    print(json.dumps(results,indent=2,allow_nan=False))
    if not all(r["exact_rows"] for r in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
