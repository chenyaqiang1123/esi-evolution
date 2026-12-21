"""Offline prerequisite for DC-Bench cross-reader memory experiments.

Qualification uses supplied true state (oracle) and an identical shared blind
prompt. No history encoder, candidate claim, model API, or action execution.
"""
import argparse
from collections import defaultdict
import hashlib
import json
import math
import os
import re
import tempfile
from pathlib import Path
import platform
import statistics
import time
import urllib.request

from .dc_bench_calibration import DOMAINS, REVISION, SOURCE, LOCK, verified

INPUT_LOCK = Path(__file__).with_name("dc_reader_gate_inputs.json")
DELIVERY_LOCK = Path(__file__).with_name("dc_reader_gate_delivery_inputs.json")
DELIVERY_METHODS = ("ledger_events", "resum_fixed")
CAPS = (4096, 16384, 65536)
SEED = 20261221
MODELS = {
    "qwen": {
        "repo": "Qwen/Qwen2.5-1.5B-Instruct-GGUF",
        "revision": "91cad51170dc346986eccefdc2dd33a9da36ead9",
        "file": "qwen2.5-1.5b-instruct-q4_k_m.gguf",
        "bytes": 1117320736,
        "sha256": "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
    },
    "smollm": {
        "repo": "HuggingFaceTB/SmolLM2-1.7B-Instruct-GGUF",
        "revision": "2d4a76a30b4af41ecd395c35725ac11688d4cfe4",
        "file": "smollm2-1.7b-instruct-q4_k_m.gguf",
        "bytes": 1055609536,
        "sha256": "decd2598bc2c8ed08c19adc3c8fdd461ee19ed5708679d1c54ef54a5a30d4f33",
    },
}


# The only statuses produced by infer_arm after an attempted inference.
# Missing/unexecuted calls must be absent from the observed prefix.
OBSERVED_STATUSES = ("ok", "invalid_output", "RuntimeError", "ValueError")
EXCEPTION_STATUSES = ("RuntimeError", "ValueError")
CONTEXT = 4096
MAX_TOKENS = 32
LEGACY_QWEN_REPORT = "b4ddeabacc98890fb8c16e7a6e8af1d4289f6885fe0aadf4c5bea5cf6228a09d"
LEGACY_SMOLLM_CHECKPOINT = "0b6f0346fb1dd9b509377a466b3b36c42065425ccd08431eb6c89b6ce94bff75"
QWEN_TEMPLATE = "d5495a1e5db0611132a97e46a65dbb64a642a499421228b9c8b93229097fa9a4"


def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode("utf-8")).hexdigest()


def require_fields(actual, expected):
    if not isinstance(actual, dict) or any(
            type(actual.get(k)) is not type(v) or actual[k] != v for k, v in expected.items()):
        raise ValueError("protocol/model/runtime mismatch")


def is_sha256(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def nonnegative_time(value):
    try:
        return type(value) in (float, int) and math.isfinite(value) and value >= 0
    except OverflowError:
        return False


def verify_runtime(runtime, fixed, template=None):
    require_fields(runtime, fixed)
    for name in ("python", "machine", "effective_chat_format", "llama_cpp_python"):
        if not isinstance(runtime.get(name), str) or not runtime[name].strip():
            raise ValueError("missing runtime identity: " + name)
    if (not is_sha256(runtime.get("chat_template_sha256"))
            or runtime["chat_template_sha256"] == hashlib.sha256(b"").hexdigest()):
        raise ValueError("missing or invalid chat template digest")
    if template is not None and (runtime["chat_template_sha256"] != template
                                 or runtime["effective_chat_format"] != "chat_template.default"):
        raise ValueError("chat template identity mismatch")


def read_report(path):
    def unique(pairs):
        fields = {}
        for k, v in pairs:
            if k in fields:
                raise ValueError("duplicate JSON evidence key")
            fields[k] = v
        return fields

    def nonfinite(value):
        raise ValueError("nonfinite JSON evidence value: " + value)

    return json.loads(path.read_text(), object_pairs_hook=unique, parse_constant=nonfinite)


def _write_json_temp(path, data):
    """Fsync a complete JSON snapshot before making it visible."""
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                     prefix="." + path.name + ".", delete=False) as tmp:
        try:
            tmp.write(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
            tmp.flush()
            os.fsync(tmp.fileno())
        except BaseException:
            Path(tmp.name).unlink(missing_ok=True)
            raise
        return Path(tmp.name)


def write_new_json(path, data):
    """Publish a complete new file exclusively; never replace existing evidence."""
    tmp = _write_json_temp(path, data)
    try:
        os.link(tmp, path)  # same directory, fails even for an existing symlink
    finally:
        tmp.unlink(missing_ok=True)


class OutputJournal:
    """Exclusive per-output checkpoint; no old final or partial is overwritten."""

    def __init__(self, output, initial):
        self.output = output
        self.partial = output.with_name(output.name + ".partial.json")
        legacy = output.with_suffix(".partial.json")
        if any(os.path.lexists(p) for p in (output, self.partial, legacy)):
            raise FileExistsError("existing final or partial evidence; choose a new output")
        # Atomically claim the journal, even if two runs race on the same path.
        write_new_json(self.partial, initial)

    def checkpoint(self, data):
        tmp = _write_json_temp(self.partial, data)
        try:
            os.replace(tmp, self.partial)
        finally:
            tmp.unlink(missing_ok=True)

    def finish(self, data):
        # Does not overwrite another final writer or change the partial's meaning.
        write_new_json(self.output, data)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def dev_group(domain, task):
    return int(digest(f"esi-dc-split-v1:{domain}:{task}"), 16) % 5 == 0


def rank(domain, value):
    return digest(f"esi-dc-reader-gate-v1:{domain}:{value}")


def without_state(prompt):
    marker = "KNOWN STATE (supplied, and correct)\n"
    if prompt.count(marker) != 1:
        raise ValueError("missing/ambiguous oracle state")
    start = prompt.index(marker)
    end = prompt.index("-" * 60, start)
    return prompt[:start] + prompt[end:]


def load(root, download=False):
    lock = json.loads(INPUT_LOCK.read_text())
    expected = {f"{d}/{d}_release_{s}.jsonl" for d in DOMAINS for s in ("pairs", "oracle", "blind")}
    if set(lock) != expected:
        raise ValueError("incomplete input lock")
    old_lock = json.loads(LOCK.read_text())
    selected = []
    roster = []
    for domain in DOMAINS:
        inputs = {}
        for suffix in ("pairs", "oracle", "blind"):
            name = f"{domain}/{domain}_release_{suffix}.jsonl"
            path = root / name
            if suffix == "pairs" and lock[name] != old_lock[name]:
                raise ValueError("pair reference differs from prior full audit")
            if download and not path.exists():
                path.parent.mkdir(parents=True, exist_ok=True)
                with urllib.request.urlopen(f"{SOURCE}/resolve/{REVISION}/{name}", timeout=90) as response:
                    raw = response.read(lock[name]["bytes"] + 1)
                if len(raw) != lock[name]["bytes"] or hashlib.sha256(raw).hexdigest() != lock[name]["sha256"]:
                    raise ValueError("download mismatch")
                path.write_bytes(raw)
            inputs[suffix] = [json.loads(x) for x in verified(path, lock[name]).splitlines()]
        pairs, oracle, blind = (inputs[s] for s in ("pairs", "oracle", "blind"))
        p = {x["pair_id"]: x for x in pairs}
        o = {(x["pair_id"], x["arm"]): x for x in oracle}
        b = {x["pair_id"]: x for x in blind}
        if len(pairs) != 100 or len(p) != 100 or len(oracle) != 200 or len(o) != 200 or len(blind) != 100 or len(b) != 100:
            raise ValueError("wrong or duplicate pair/arm roster")
        if set(o) != {(k, a) for k in p for a in ("A", "B")} or set(b) != set(p):
            raise ValueError("oracle or blind roster mismatch")
        for pair_id, x in p.items():
            z = b[pair_id]
            if z["arm"] != "Z" or z["correct"] or not x["action_set"] or len(set(x["action_set"])) != len(x["action_set"]):
                raise ValueError("invalid shared blind arm")
            for a in ("A", "B"):
                s = o[pair_id, a]
                gold = x[f"answers_{a.lower()}"]
                if not gold or not set(gold) <= set(x["action_set"]):
                    raise ValueError("invalid answer reference")
                if set(s["correct"]) != set(gold) or set(z[f"answers_{a.lower()}"]) != set(gold):
                    raise ValueError("answer reference mismatch")
                if s["action_set"] != x["action_set"] or z["action_set"] != x["action_set"]:
                    raise ValueError("action set mismatch")
                if without_state(s["prompt"]) != z["prompt"]:
                    raise ValueError("oracle/blind non-state fields differ")
            if set(x["answers_a"]) & set(x["answers_b"]):
                raise ValueError("gold action sets overlap")
        groups = {x["task_id"] for x in pairs}
        dev = sorted((g for g in groups if dev_group(domain, g)), key=lambda g: rank(domain, g))
        if len(dev) < 2:
            raise ValueError("insufficient development groups")
        roster.append({"domain": domain, "pairs": len(p), "groups": len(groups), "development_groups": len(dev),
                       "reserved_groups": len(groups) - len(dev)})
        for g in dev[:2]:
            x = min((x for x in pairs if x["task_id"] == g), key=lambda x: rank(domain, x["pair_id"]))
            k = x["pair_id"]
            selected.append((domain, x, o[k, "A"], o[k, "B"], b[k]))
    return roster, selected



def delivery_summary(pair_lengths):
    """Measure delivered state payload, not persistent or creation overhead."""
    arms = [n for per_pair in pair_lengths for n in per_pair]
    if not arms or any(len(p) != 2 for p in pair_lengths):
        raise ValueError("incomplete paired byte measurement")
    return {
        "arms": len(arms), "pairs": len(pair_lengths), "min_bytes": min(arms),
        "median_bytes": statistics.median(arms), "max_bytes": max(arms),
        "total_bytes": sum(arms),
        "pairs_fitting": {str(cap): sum(max(p) <= cap for p in pair_lengths) for cap in CAPS},
    }


def audit_delivery(root, download=False):
    """Check actual published payload sizes for the two strong controls."""
    lock = json.loads(DELIVERY_LOCK.read_text())
    inputs = json.loads(INPUT_LOCK.read_text())
    expected = {f"{d}/{d}_release_{m}_arms.jsonl" for d in DOMAINS for m in DELIVERY_METHODS}
    if set(lock) != expected:
        raise ValueError("delivery roster mismatch")
    result = {}
    marker = "MEMORY (kept by the agent in place of its history)\n"
    for method in DELIVERY_METHODS:
        sizes = []
        for domain in DOMAINS:
            base = f"{domain}/{domain}_release_"
            pairs = {r["pair_id"]: r for r in (json.loads(line) for line in verified(
                root / (base + "pairs.jsonl"), inputs[base + "pairs.jsonl"]).splitlines())}
            blind = {r["pair_id"]: r for r in (json.loads(line) for line in verified(
                root / (base + "blind.jsonl"), inputs[base + "blind.jsonl"]).splitlines())}
            name = base + method + "_arms.jsonl"
            path = root / name
            if download and not path.exists():
                with urllib.request.urlopen(f"{SOURCE}/resolve/{REVISION}/{name}", timeout=90) as response:
                    raw = response.read(lock[name]["bytes"] + 1)
                if len(raw) != lock[name]["bytes"] or hashlib.sha256(raw).hexdigest() != lock[name]["sha256"]:
                    raise ValueError("delivery download mismatch")
                path.write_bytes(raw)
            rows = [json.loads(line) for line in verified(path, lock[name]).splitlines()]
            measured = {}
            for row in rows:
                pair, arm = row["pair_id"], row["arm"]
                k = pair, arm
                if pair not in pairs or arm not in ("A", "B") or k in measured:
                    raise ValueError("unexpected delivery identity")
                state = row["state"]
                if not isinstance(state, str):
                    raise ValueError("non-text state")
                block = marker + state + "\n\n"
                if row["prompt"].count(block) != 1:
                    raise ValueError("ambiguous state block")
                if row["prompt"].replace(block, "", 1) != blind[pair]["prompt"]:
                    raise ValueError("non-memory prompt fields differ")
                if (row["action_set"] != blind[pair]["action_set"] or
                        set(row["correct"]) != set(pairs[pair][f"answers_{arm.lower()}"])):
                    raise ValueError("action choices/references differ")
                measured[k] = len(state.encode("utf-8"))
            if set(measured) != {(p, a) for p in pairs for a in ("A", "B")}:
                raise ValueError("incomplete delivered payload roster")
            sizes.extend((measured[p, "A"], measured[p, "B"]) for p in pairs)
        result[method] = delivery_summary(sizes)
    return {"source_revision": REVISION, "unit": "UTF-8 state payload bytes", "results": result}


def sha_file(path, expected):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while block := stream.read(1024 * 1024):
            h.update(block)
    if path.stat().st_size != expected["bytes"] or h.hexdigest() != expected["sha256"]:
        raise ValueError("model digest or size mismatch")


def score(rows):
    by_pair = defaultdict(dict)
    for row in rows:
        pair = by_pair[row["pair"]]
        if row["status"] not in OBSERVED_STATUSES or any(type(row[k]) is not bool for k in ("correct_a", "correct_b")):
            raise ValueError("not an observed call status or invalid correctness")
        if row["status"] != "ok" and (row["correct_a"] or row["correct_b"]):
            raise ValueError("failed call cannot be correct")
        if row["correct_a"] and row["correct_b"]:
            raise ValueError("disjoint references cannot both be correct")
        if row["arm"] in pair:
            raise ValueError("duplicate scored arm")
        pair[row["arm"]] = row
    if len(by_pair) != 16 or any(set(v) != {"A", "B", "Z"} for v in by_pair.values()):
        raise ValueError("incomplete scored roster")
    oracle_pairs = sum(p["A"]["correct_a"] and p["B"]["correct_b"] for p in by_pair.values())
    errors = sum(row["status"] != "ok" for row in rows)
    return {
        "pairs": len(by_pair), "calls": len(rows), "oracle_pairs_correct": oracle_pairs,
        "oracle_arms_correct": sum(p["A"]["correct_a"] + p["B"]["correct_b"] for p in by_pair.values()),
        "blind_pairs_correct": sum(p["Z"]["correct_a"] and p["Z"]["correct_b"] for p in by_pair.values()),
        "blind_arms_correct": sum(p["Z"]["correct_a"] + p["Z"]["correct_b"] for p in by_pair.values()),
        "failed_or_invalid_calls": errors,
        "prompt_tokens": sum(r["prompt_tokens"] or 0 for r in rows),
        "completion_tokens": sum(r["completion_tokens"] or 0 for r in rows),
        "calls_with_token_counts": sum(r["prompt_tokens"] is not None and r["completion_tokens"] is not None for r in rows),
        "eligible": oracle_pairs >= 4 and errors == 0,
    }



def verify_report(report, selected):
    """Verify archived outcome/roster against source references without inference."""
    if "status" in report:
        raise ValueError("partial or status-marked report is not a final observation")
    if report.get("model") not in MODELS or report["source_revision"] != REVISION:
        raise ValueError("report source/model identity differs from lock")
    require_fields(report["model_source"], MODELS[report["model"]])
    if report["model_source"] != MODELS[report["model"]]:
        raise ValueError("unexpected model source fields")
    runtime = report.get("runtime")
    fixed = {"context": CONTEXT, "seed": SEED, "temperature": 0, "max_tokens": MAX_TOKENS,
             "n_batch": 512, "gpu_layers": 0, "llama_cpp_python": "0.3.38"}
    verify_runtime(runtime, fixed, QWEN_TEMPLATE if report["model"] == "qwen" else None)
    if type(runtime.get("threads")) is not int or runtime["threads"] < 1:
        raise ValueError("invalid thread count")
    if "n_threads_batch" not in runtime:
        if canonical_digest(report) != LEGACY_QWEN_REPORT:
            raise ValueError("unidentified legacy runtime without batch thread count")
    else:
        require_fields(runtime, {"n_threads_batch": runtime["threads"]})
        if any("finish_reason" not in row for row in report["rows"]):
            raise ValueError("missing finish reason in new report")
    expected_count = verify_rows(report["rows"], selected)
    if len(report["rows"]) != expected_count or canonical_digest(score(report["rows"])) != canonical_digest(report["summary"]):
        raise ValueError("report roster or summary mismatch")
    return report["summary"]


def verify_row(row, domain, pair, entry):
    """Validate an observed arm against its fixed source reference."""
    if row["pair"] != digest(domain + ":" + pair["pair_id"]) or row["arm"] != entry["arm"]:
        raise ValueError("scored identity mismatch")
    if (row["domain"] != domain or row["task_group"] != digest(domain + ":" + pair["task_id"])
            or row["change"] != pair["type"] or row["prompt_sha256"] != digest(entry["prompt"])):
        raise ValueError("scored metadata mismatch")
    status = row["status"]
    if status not in OBSERVED_STATUSES:
        raise ValueError("unknown or unexecuted status is not an observation")
    if not nonnegative_time(row["elapsed_seconds"]):
        raise ValueError("invalid observed elapsed time")
    action = row["action_sha256"]
    if action is not None and not is_sha256(action):
        raise ValueError("invalid action digest")
    ok = status == "ok"
    candidate = action in {digest(x) for x in entry["action_set"]}
    if "finish_reason" in row:
        finish = row["finish_reason"]
        if finish is not None and not isinstance(finish, str):
            raise ValueError("invalid finish reason type")
        if (status in EXCEPTION_STATUSES and finish is not None
                or status == "ok" and finish != "stop"
                or status == "invalid_output" and candidate and finish == "stop"):
            raise ValueError("finish reason contradicts observation status")
    if ok and not candidate:
        raise ValueError("successful prediction is not a candidate action")
    for arm in ("a", "b"):
        correct = ok and action in {digest(x) for x in pair[f"answers_{arm}"]}
        if row[f"correct_{arm}"] is not correct:
            raise ValueError("prediction score mismatch")
    prompt, completion = row["prompt_tokens"], row["completion_tokens"]
    if status in EXCEPTION_STATUSES:
        # No returned completion/usage in this protocol. The attempt is a
        # scored failure, but its unknown consumption is not an observed zero.
        if action is not None or prompt is not None or completion is not None:
            raise ValueError("exception row must not claim a returned action or token usage")
    elif (type(prompt) is not int or type(completion) is not int
          or prompt <= 0 or not 0 <= completion <= MAX_TOKENS
          or prompt + completion > CONTEXT or (ok and completion == 0)):
        raise ValueError("token counts violate the fixed completion/context budget")


def verify_rows(rows, selected):
    """Check identity, outcome and fixed order; a partial prefix is not a full report."""
    expected = {}
    for domain, pair, a, b, z in selected:
        for entry in (a, b, z):
            k = digest(domain + ":" + pair["pair_id"]), entry["arm"]
            expected[k] = (domain, pair, entry)
    observed = set()
    for row in rows:
        k = row["pair"], row["arm"]
        if k not in expected or k in observed:
            raise ValueError("unexpected or duplicate scored identity")
        observed.add(k)
        domain, pair, entry = expected[k]
        verify_row(row, domain, pair, entry)
    order = [(r["pair"], r["arm"]) for r in rows]
    if order != list(expected)[:len(order)]:
        raise ValueError("report is not the predetermined ordered prefix")
    return len(expected)



def incomplete_summary(rows, selected):
    """Report only observed counts and a rigorous maximum possible paired score."""
    count = verify_rows(rows, selected)
    if not 0 < len(rows) < count:
        raise ValueError("checkpoint must be nonempty and incomplete")
    correct = defaultdict(dict)
    for r in rows:
        if r["arm"] in ("A", "B"):
            correct[r["pair"]][r["arm"]] = r[f"correct_{r['arm'].lower()}"]
    completed = sum(len(v) == 2 for v in correct.values())
    both = sum(len(v) == 2 and all(v.values()) for v in correct.values())
    # Each pair having ANY incorrect observed oracle arm is already irrecoverable.
    impossible = sum(not all(v.values()) for v in correct.values())
    return {"scheduled_calls": count, "completed_calls": len(rows),
            "oracle_pairs_completed": completed, "oracle_pairs_correct_so_far": both,
            "oracle_pairs_max_possible": count // 3 - impossible,
            "failed_or_invalid_calls": sum(r["status"] != "ok" for r in rows)}


def verify_checkpoint(report, selected):
    if report.get("model") not in MODELS or report["source_revision"] != REVISION:
        raise ValueError("checkpoint model/source mismatch")
    require_fields(report["model_source"], MODELS[report["model"]])
    if report["model_source"] != MODELS[report["model"]]:
        raise ValueError("unexpected model source fields")
    if report["status"] != "incomplete_resource_stop":
        raise ValueError("checkpoint must be marked incomplete")
    if "runtime" not in report:
        # Only the exact historical SmolLM checkpoint lacks actual runtime
        # metadata. Do not accept another report claiming this exception.
        if canonical_digest(report) != LEGACY_SMOLLM_CHECKPOINT:
            raise ValueError("unidentified legacy checkpoint without runtime")
    else:
        runtime = report["runtime"]
        verify_runtime(runtime, {"context": CONTEXT, "seed": SEED, "temperature": 0,
                                "max_tokens": MAX_TOKENS, "n_batch": 512, "gpu_layers": 0,
                                "llama_cpp_python": "0.3.38"},
                       QWEN_TEMPLATE if report["model"] == "qwen" else None)
        if type(runtime.get("threads")) is not int or runtime["threads"] < 1:
            raise ValueError("invalid thread count")
        require_fields(runtime, {"n_threads_batch": runtime["threads"]})
        if any("finish_reason" not in row for row in report["rows"]):
            raise ValueError("missing finish reason in new checkpoint")
    if canonical_digest(incomplete_summary(report["rows"], selected)) != canonical_digest(report["summary"]):
        raise ValueError("checkpoint summary mismatch")
    return report["summary"]


def infer_arm(llm, domain, pair, entry):
    """Fresh context, original exact action grammar, no extra prompt text."""
    import llama_cpp
    llm.reset()
    grammar = llama_cpp.LlamaGrammar.from_string("root ::= " + " | ".join(
        json.dumps(action, ensure_ascii=False) for action in entry["action_set"]), verbose=False)
    begin = time.perf_counter()
    action = None
    finish = None
    usage = {}
    status = "ok"
    try:
        result = llm.create_chat_completion(
            messages=[{"role": "user", "content": entry["prompt"]}],
            grammar=grammar, temperature=0, max_tokens=MAX_TOKENS, seed=SEED)
        action = result["choices"][0]["message"]["content"]
        usage = result["usage"]
        finish = result["choices"][0]["finish_reason"]
        if action not in entry["action_set"] or finish != "stop":
            status = "invalid_output"
    except (RuntimeError, ValueError) as exc:
        status = "ValueError" if isinstance(exc, ValueError) else "RuntimeError"
        action, usage, finish = None, {}, None
    ok = status == "ok"
    row = {
        "domain": domain, "pair": digest(domain + ":" + pair["pair_id"]),
        "task_group": digest(domain + ":" + pair["task_id"]), "change": pair["type"],
        "arm": entry["arm"], "status": status, "finish_reason": finish,
        "prompt_sha256": digest(entry["prompt"]),
        "action_sha256": digest(action) if isinstance(action, str) else None,
        "correct_a": bool(ok and action in pair["answers_a"]),
        "correct_b": bool(ok and action in pair["answers_b"]),
        "prompt_tokens": usage.get("prompt_tokens"), "completion_tokens": usage.get("completion_tokens"),
        "elapsed_seconds": time.perf_counter() - begin,
    }
    return row


def run_reader(key, model_dir, selected, threads, output):
    import llama_cpp

    if llama_cpp.__version__ != "0.3.38":
        raise ValueError("runtime version mismatch")
    spec = MODELS[key]
    path = model_dir / spec["file"]
    journal = OutputJournal(output, {"status": "in_progress", "model": key, "rows": []})
    sha_file(path, spec)
    llm = llama_cpp.Llama(model_path=str(path), n_ctx=4096, n_threads=threads,
                          n_threads_batch=threads, n_batch=512, n_gpu_layers=0,
                          seed=SEED, verbose=False)
    runtime = {"llama_cpp_python": llama_cpp.__version__, "python": platform.python_version(),
               "machine": platform.machine(), "threads": threads, "n_threads_batch": threads,
               "context": CONTEXT, "seed": SEED, "effective_chat_format": str(llm.chat_format),
               "chat_template_sha256": digest(llm.metadata.get("tokenizer.chat_template", "")),
               "temperature": 0, "max_tokens": MAX_TOKENS, "n_batch": 512, "gpu_layers": 0}
    verify_runtime(runtime, {"context": CONTEXT, "max_tokens": MAX_TOKENS},
                   QWEN_TEMPLATE if key == "qwen" else None)
    rows = []
    for domain, pair, a, b, z in selected:
        for entry in (a, b, z):
            row = infer_arm(llm, domain, pair, entry)
            verify_row(row, domain, pair, entry)
            rows.append(row)
            print(key, domain, entry["arm"], row["status"], row["correct_a"], row["correct_b"], flush=True)
            # Durable local partial checkpoint; incomplete results cannot pass qualification.
            journal.checkpoint({"status": "in_progress", "model": key, "source_revision": REVISION,
                                "model_source": spec, "runtime": runtime, "rows": rows})
    report = {
        "model": key, "model_source": spec, "source_revision": REVISION,
        "runtime": runtime,
        "summary": score(rows), "rows": rows,
    }
    verify_report(report, selected)
    journal.finish(report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--model", choices=MODELS)
    parser.add_argument("--model-dir", type=Path)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--verify-report", type=Path, nargs="+")
    parser.add_argument("--verify-checkpoint", type=Path)
    parser.add_argument("--delivery-audit", type=Path, help="write published delivery-byte audit JSON")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    roster, selected = load(args.data, args.download)
    print(json.dumps({"roster": roster, "selected": len(selected)}, sort_keys=True))
    if args.delivery_audit:
        audit = audit_delivery(args.data, args.download)
        write_new_json(args.delivery_audit, audit)
        print(json.dumps(audit, sort_keys=True))
    if args.verify_report:
        reports = [read_report(path) for path in args.verify_report]
        if len(reports) > 1 and (len(reports) != len(MODELS) or {r["model"] for r in reports} != set(MODELS)):
            raise ValueError("joint evidence must contain each fixed reader exactly once")
        for report in reports:
            print(json.dumps(verify_report(report, selected), sort_keys=True))
    if args.verify_checkpoint:
        report = read_report(args.verify_checkpoint)
        print(json.dumps(verify_checkpoint(report, selected), sort_keys=True))
    if args.model:
        if args.model_dir is None or args.output is None or args.threads < 1:
            parser.error("--model requires --model-dir, --output and positive --threads")
        report = run_reader(args.model, args.model_dir, selected, args.threads, args.output)
        print(json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
