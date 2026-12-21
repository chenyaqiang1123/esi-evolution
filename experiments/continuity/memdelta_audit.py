"""Audit published MemDelta results against the already pinned LongMemEval-S data.

No inference or new scoring, no candidate encoding, no private or paid resource.
The author's released uniform-judge correction specifies the verdict mapping.
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import urllib.request

from .lme_baseline import SOURCE_SHA256

SOURCE = "https://huggingface.co/datasets/memdelta-bench/memdelta-benchmark"
REVISION = "a8f77cf96340fc79af9a7c6ba24bae9dbd964be8"
LOCK = Path(__file__).with_name("memdelta_inputs.json")
MODELS = ("gpt-4o-mini", "claude-sonnet", "gemini-2.5-flash")
FULL, RAG = "s1_full_context", "s4_verbatim_rag"
CORRECTED = {"s0_no_memory", RAG, "s_random_rag"}
FILES = {
    "data/gpt4o_mini-00000-of-00001.parquet": (MODELS[0], 2688),
    "data/sonnet-00000-of-00001.parquet": (MODELS[1], 1800),
    "data/gemini-00000-of-00001.parquet": (MODELS[2], 200),
    "data/sonnet_truncated-00000-of-00001.parquet": (MODELS[1], 100),
}
VALIDATION = ("validation/gpt_uniform_sonnet_verdicts.jsonl", "validation/haiku_verdicts.jsonl")
MAPPING = "code/scripts/uniform_judge_analysis.py"
JUDGES = ("released_mixed", "uniform_gpt", "uniform_haiku", "both_uniform_agree_correct")


def verify_files(root, download=False):
    lock = json.loads(LOCK.read_text())
    if set(lock) != set(FILES) | set(VALIDATION) | {MAPPING}:
        raise ValueError("incomplete MemDelta file lock")
    for name, spec in lock.items():
        path = root / name
        if download and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(f"{SOURCE}/resolve/{REVISION}/{name}", timeout=90) as response:
                raw = response.read(spec["bytes"] + 1)
            if len(raw) != spec["bytes"] or hashlib.sha256(raw).hexdigest() != spec["sha256"]:
                raise ValueError("source download mismatch")
            path.write_bytes(raw)
        raw = path.read_bytes()
        if len(raw) != spec["bytes"] or hashlib.sha256(raw).hexdigest() != spec["sha256"]:
            raise ValueError(f"source integrity mismatch: {name}")


def canonical(path):
    # Verify full canonical S file from the existing calibration. Only use
    # question ID, question type and answer; no haystack data is redistributed.
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SOURCE_SHA256:
            raise ValueError("canonical corpus digest mismatch")
    with path.open() as f:
        records = json.load(f)
    result = {}
    for record in records:
        key = record["question_id"]
        answer = record["answer"]
        if key in result or type(answer) not in (str, int):
            raise ValueError("unexpected question/answer")
        result[key] = (record["question_type"], str(answer))
    if len(records) != 500 or len(result) != 500:
        raise ValueError("canonical roster mismatch")
    return result


def key(row):
    return row["model"], row["strategy"], row["question_id"]


def load_results(root, gold):
    import pyarrow.parquet as pq

    rows = {}
    for name, (model, count) in FILES.items():
        batch = pq.read_table(root / name).to_pylist()
        if len(batch) != count:
            raise ValueError("published file row count mismatch")
        for row in batch:
            k = key(row)
            if k in rows or k[0] != model or k[2] not in gold:
                raise ValueError("duplicate, foreign, or wrong-model result")
            if (row["question_type"], row["ground_truth"]) != gold[k[2]]:
                raise ValueError("canonical answer/type differs")
            if type(row["score"]) is not bool or any(
                type(row[field]) is not int or row[field] < 0
                for field in ("tokens_in", "tokens_out")
            ):
                raise ValueError("invalid published verdict or usage")
            rows[k] = row
    if {k[2] for k in rows} != set(gold) or len(rows) != 4788:
        raise ValueError("published result roster mismatch")
    return rows


def load_verdicts(path, rows, expected):
    verdicts = {}
    for line in path.read_text().splitlines():
        row = json.loads(line)
        k = key(row)
        if k not in expected or k in verdicts or row["key"] != "|".join(k):
            raise ValueError("foreign or duplicate verdict")
        if row["question_type"] != rows[k]["question_type"] or (
            type(row["score_gpt4o_mini"]) is not bool or row["score_gpt4o_mini"] != rows[k]["score"]
        ) or type(row["score_haiku"]) is not bool:
            raise ValueError("original verdict or identity differs")
        verdicts[k] = row["score_haiku"]
    if set(verdicts) != expected:
        raise ValueError("missing verdict coverage")
    return verdicts


def paired(a, b):
    """Four exhaustive cells, ordered full then retrieval; count, not rate."""
    if set(a) != set(b):
        raise ValueError("unpaired comparison")
    counts = Counter((a[i], b[i]) for i in a)
    return {
        "n": len(a),
        "full_correct": sum(a.values()),
        "rag_correct": sum(b.values()),
        "both_correct": counts[True, True],
        "full_only": counts[True, False],
        "rag_only": counts[False, True],
        "neither": counts[False, False],
    }


def joint_compare(verdicts, ids):
    """Same question succeeds under all three *published runs* of a strategy.

    This is not proof that delivered memory artifacts were byte-identical.
    """
    f = {i: all(verdicts[m, FULL, i] for m in MODELS) for i in ids}
    r = {i: all(verdicts[m, RAG, i] for m in MODELS) for i in ids}
    return paired(f, r)


def audit(rows, gold, gpt_patch, haiku):
    raw = {k: v["score"] for k, v in rows.items()}
    uniform = {**raw, **gpt_patch}
    dual = {k: uniform[k] and haiku[k] for k in raw}
    judges = dict(zip(JUDGES, (raw, uniform, haiku, dual)))
    groups = defaultdict(set)
    for m, s, i in rows:
        groups[m, s].add(i)
    common = set.intersection(*(groups[m, s] for m in MODELS for s in (FULL, RAG)))
    if len(common) != 100 or len(gpt_patch) != 1500 or len(haiku) != len(rows):
        raise ValueError("unexpected comparison coverage")
    # Do not use the reserved sample for new model/encoder selection. This is a
    # secondary analysis of already-public outcomes, not a new holdout test.
    dev = set(sorted(gold, key=lambda i: hashlib.sha256(i.encode()).digest())[:80])
    strata = {"all": common, "answerable": {i for i in common if not i.endswith("_abs")},
              "abstention": {i for i in common if i.endswith("_abs")}}
    results = {}
    for label, v in judges.items():
        per_reader = {}
        for m in MODELS:
            per_reader[m] = paired({i: v[m, FULL, i] for i in common},
                                   {i: v[m, RAG, i] for i in common})
        opposite = 0
        for i in common:
            changes = {int(v[m, FULL, i]) - int(v[m, RAG, i]) for m in MODELS}
            opposite += 1 in changes and -1 in changes
        results[label] = {"models": per_reader, "joint": {s: joint_compare(v, ids)
                          for s, ids in strata.items()}, "opposite_within_question_directions": opposite}
    usage = {}
    for model in MODELS:
        usage[model] = {}
        for strategy in (FULL, RAG):
            run = [rows[model, strategy, i] for i in common]
            usage[model][strategy] = {k: sum(r[k] for r in run) for k in ("tokens_in", "tokens_out")}
    roster = [{"model": m, "strategy": s, "rows": len(ids),
               "released_correct": sum(raw[m, s, i] for i in ids)}
              for (m, s), ids in sorted(groups.items())]
    return {
        "source_revision": REVISION, "canonical_sha256": SOURCE_SHA256,
        "canonical_questions": len(gold), "source_rows": len(rows),
        "uniform_gpt_patched_rows": len(gpt_patch),
        "uniform_gpt_changed_verdicts": sum(raw[k] != v for k, v in gpt_patch.items()),
        "uniform_haiku_rows": len(haiku),
        "uniform_haiku_changed_vs_released": sum(raw[k] != v for k, v in haiku.items()),
        "uniform_judges_disagree": sum(uniform[k] != haiku[k] for k in raw),
        "roster": roster,
        "shared_questions": len(common),
        "shared_question_types": dict(sorted(Counter(gold[i][0] for i in common).items())),
        "shared_development_questions": len(common & dev),
        "shared_reserved_questions": len(common - dev),
        "shared_abstention_questions": len(strata["abstention"]),
        "shared_results": results, "shared_query_usage": usage,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path)
    parser.add_argument("canonical_s", type=Path)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    verify_files(args.source_dir, args.download)
    gold = canonical(args.canonical_s)
    rows = load_results(args.source_dir, gold)
    ambiguous = {k for k in rows if k[0] == MODELS[1] and k[1] in CORRECTED}
    patch = load_verdicts(args.source_dir / VALIDATION[0], rows, ambiguous)
    haiku = load_verdicts(args.source_dir / VALIDATION[1], rows, set(rows))
    result = audit(rows, gold, patch, haiku)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print("verified", result["source_rows"], "rows;", result["shared_questions"], "shared questions")


if __name__ == "__main__":
    main()
