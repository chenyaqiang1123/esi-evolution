"""Bounded oracle-only development feasibility, not full reader eligibility."""
import argparse
import json
import math
from pathlib import Path
import platform
import time

from .dc_reader_gate import (REVISION, SEED, digest, infer_arm, load, sha_file,
                             verify_checkpoint, verify_report, verify_row)

MODEL = {
    "repo": "bartowski/Qwen_Qwen3-4B-Instruct-2507-GGUF",
    "revision": "ae44f08e1392f39c0e474af10c3ff8355c8b6688",
    "file": "Qwen_Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
    "bytes": 2497280736,
    "sha256": "2fde00ce69dd4899c70d020845e2638353015bba0fdf161b3eb965f2bca4464e",
}
FIXED = {"threads": 8, "context": 4096, "seed": SEED, "temperature": 0,
         "max_tokens": 32, "n_batch": 512, "gpu_layers": 0, "llama_cpp_python": "0.3.38"}
TARGET = 4
LIMIT_SECONDS = 360
PROTOCOL = "oracle-short-circuit-v1"


def ordered(selected):
    if len(selected) != 16 or len({(d, p["pair_id"]) for d, p, *_ in selected}) != 16:
        raise ValueError("requires the original unique 16 development pairs")
    return sorted(selected, key=lambda x: (
        sum(len(a["prompt"].encode("utf-8")) for a in x[2:4]),
        x[0], digest(x[0] + ":" + x[1]["pair_id"])))


def inspect(rows, selected):
    """Replay exact adaptive schedule; no unseen outcomes are scored."""
    roster = ordered(selected)
    i = 0
    arm = 0
    lower = failed = 0
    for row in rows:
        if lower >= TARGET or len(roster) - failed < TARGET or i >= len(roster):
            raise ValueError("call after decisive threshold")
        domain, pair, a, b, _ = roster[i]
        entry = (a, b)[arm]
        verify_row(row, domain, pair, entry)
        elapsed = row["elapsed_seconds"]
        if type(elapsed) not in (float, int) or not math.isfinite(elapsed) or elapsed < 0:
            raise ValueError("invalid elapsed time")
        if not row["correct_" + entry["arm"].lower()]:
            failed += 1
            i += 1
            arm = 0
        elif arm == 1:
            lower += 1
            i += 1
            arm = 0
        else:
            arm = 1
    upper = len(roster) - failed
    outcome = ("threshold_met" if lower >= TARGET else
               "threshold_impossible" if upper < TARGET else "undecided")
    next_call = None
    if outcome == "undecided":
        domain, pair, a, b, _ = roster[i]
        next_call = (domain, pair, (a, b)[arm])
    return {
        "pairs": len(roster), "observed_calls": len(rows),
        "oracle_pairs_lower": lower, "oracle_pairs_upper": upper,
        "irrecoverable_pairs": failed, "outcome": outcome,
        "failed_or_invalid_calls": sum(r["status"] != "ok" for r in rows),
        "prompt_tokens_observed": sum(r["prompt_tokens"] or 0 for r in rows),
        "completion_tokens_observed": sum(r["completion_tokens"] or 0 for r in rows),
        "calls_with_token_counts": sum(r["prompt_tokens"] is not None and r["completion_tokens"] is not None for r in rows),
    }, next_call


def replay(report, selected):
    """Reorder archived observations; do not imply rerun speed or impute missing calls."""
    if report.get("status") == "incomplete_resource_stop":
        verify_checkpoint(report, selected)
    else:
        verify_report(report, selected)
    available = {(r["pair"], r["arm"]): r for r in report["rows"]}
    rows = []
    while True:
        summary, nxt = inspect(rows, selected)
        if nxt is None:
            reason = summary["outcome"]
            break
        domain, pair, entry = nxt
        k = digest(domain + ":" + pair["pair_id"]), entry["arm"]
        if k not in available:
            reason = "missing_archived_observation"
            break
        rows.append(available[k])
    oracle = [r for r in report["rows"] if r["arm"] != "Z"]
    return dict(model=report["model"], mode="historical_replay_no_time_stop",
                stop_reason=reason, original_observed_calls=len(report["rows"]),
                original_observed_oracle_calls=len(oracle),
                original_oracle_prompt_tokens=sum(r["prompt_tokens"] or 0 for r in oracle),
                summary=summary)


def verify(report, selected):
    if (report["protocol"] != PROTOCOL or report["source_revision"] != REVISION
            or report["model_source"] != MODEL or report["limit_seconds"] != LIMIT_SECONDS
            or report["target"] != TARGET or any(report["runtime"].get(k) != v for k, v in FIXED.items())):
        raise ValueError("protocol/model/runtime mismatch")
    summary, _ = inspect(report["rows"], selected)
    elapsed = report["inference_wall_seconds"]
    if type(elapsed) not in (int, float) or not math.isfinite(elapsed) or elapsed < sum(r["elapsed_seconds"] for r in report["rows"]):
        raise ValueError("invalid inference wall time")
    reason = report["stop_reason"]
    if summary != report["summary"]:
        raise ValueError("summary mismatch")
    if reason != (summary["outcome"] if summary["outcome"] != "undecided" else "time_limit"):
        raise ValueError("stop reason mismatch")
    if reason == "time_limit" and elapsed < LIMIT_SECONDS:
        raise ValueError("time budget not exhausted")
    previous_end = 0.0
    for row in report["rows"]:
        launch = row["launch_offset_seconds"]
        if (type(launch) not in (int, float) or not math.isfinite(launch)
                or not previous_end <= launch < LIMIT_SECONDS):
            raise ValueError("invalid launch time or call launched past budget")
        previous_end = launch + row["elapsed_seconds"]
    if previous_end > elapsed:
        raise ValueError("last call exceeds recorded run time")
    return summary


def run(model_path, selected, output):
    import llama_cpp
    if llama_cpp.__version__ != FIXED["llama_cpp_python"]:
        raise ValueError("runtime version mismatch")
    sha_file(model_path, MODEL)
    llm = llama_cpp.Llama(model_path=str(model_path), n_ctx=4096, n_threads=8,
                          n_threads_batch=8, n_batch=512, n_gpu_layers=0,
                          seed=SEED, verbose=False)
    runtime = dict(FIXED, python=platform.python_version(), machine=platform.machine(),
                   effective_chat_format=str(llm.chat_format),
                   chat_template_sha256=digest(llm.metadata.get("tokenizer.chat_template", "")))
    rows = []
    start = time.perf_counter()
    while True:
        summary, next_call = inspect(rows, selected)
        elapsed = time.perf_counter() - start
        if next_call is None or elapsed >= LIMIT_SECONDS:
            reason = summary["outcome"] if next_call is None else "time_limit"
            break
        row = infer_arm(llm, *next_call)
        row["launch_offset_seconds"] = elapsed
        rows.append(row)
        provisional, _ = inspect(rows, selected)
        print(row["domain"], row["arm"], row["status"], provisional, flush=True)
        # Durable checkpoint, deliberately not accepted as a completed report.
        part = output.with_suffix(".partial.json")
        part.write_text(json.dumps(dict(protocol=PROTOCOL, model_source=MODEL, runtime=runtime,
                                        rows=rows, summary=provisional), indent=2) + "\n")
    report = dict(protocol=PROTOCOL, source_revision=REVISION, model_source=MODEL,
                  runtime=runtime, limit_seconds=LIMIT_SECONDS, target=TARGET,
                  rows=rows, summary=summary, stop_reason=reason, inference_wall_seconds=elapsed)
    verify(report, selected)
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--download", action="store_true")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--verify", type=Path)
    group.add_argument("--model", type=Path)
    group.add_argument("--replay", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    _, selected = load(args.data, args.download)
    if args.verify:
        summary = verify(json.loads(args.verify.read_text()), selected)
    elif args.replay:
        summary = [replay(json.loads(p.read_text()), selected) for p in args.replay]
    else:
        if not args.output:
            parser.error("--model requires --output")
        summary = run(args.model, selected, args.output)
    print(json.dumps(summary, sort_keys=True))


if __name__ == "__main__":
    main()
