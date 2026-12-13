"""EXP-014: exploratory ordinary historical-data drift study, not ACB-K."""
import argparse
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
import sys
from time import perf_counter
import warnings

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits

SOURCE = "https://doi.org/10.24432/C5RP6W"
SEEDS = tuple(range(20261213, 20261223))
TARGETS = tuple(range(6, 11))
LABELS = tuple(range(1, 7))
GROUPS = ("recent-only", "historical-mix", "randomized-history",
          "recent-small")
PINS = {"numpy": "2.2.6", "scipy": "1.15.3", "scikit-learn": "1.6.1",
        "joblib": "1.5.1", "threadpoolctl": "3.6.0"}
PYTHON_VERSION = (3, 12)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def version_info():
    return {"python": platform.python_version(), "platform": platform.platform(),
            "packages": {k: importlib.metadata.version(k) for k in PINS}}


def verify_runtime():
    info = version_info()
    if tuple(map(int, info["python"].split(".")[:2])) != PYTHON_VERSION or info["packages"] != PINS:
        raise ValueError("Runtime differs from candidate lock; no empirical execution")
    return info


def parse_batch(raw):
    """Strict dense indexed format for UCI 224; fail rather than infer missing fields."""
    features, labels = [], []
    for n, line in enumerate(raw.decode("ascii").splitlines(), 1):
        parts = line.split()
        if not parts:
            continue
        if ";" in parts[0]:
            raise ValueError(f"line {n}: concentration variant (UCI 270), expected UCI 224")
        if len(parts) != 129:
            raise ValueError(f"line {n}: expected class and 128 indexed values")
        label = int(parts[0])
        if label not in LABELS:
            raise ValueError(f"line {n}: invalid class")
        row = []
        for i, field in enumerate(parts[1:], 1):
            key, val = field.split(":")
            if int(key) != i:
                raise ValueError(f"line {n}: noncanonical feature index")
            row.append(float(val))
        if not np.isfinite(row).all():
            raise ValueError(f"line {n}: nonfinite feature")
        features.append(row)
        labels.append(label)
    if not labels:
        raise ValueError("empty batch")
    return np.asarray(features, dtype=np.float64), np.asarray(labels, dtype=np.int64)


def load_reviewed_data(directory, review, exploratory=False):
    """Checks declarations and raw hashes only; does not authenticate reviewer."""
    import re
    required = ("protocol_commit", "code_commit", "source", "acquired_on",
                "batch10_revision_reference", "rights_review_reference", "sha256")
    if not exploratory:
        required = ("reviewer", "review_reference") + required
    if not isinstance(review, dict) or any(k not in review for k in required):
        raise ValueError("review manifest incomplete")
    for k in required[:-1]:
        if not isinstance(review[k], str) or not review[k].strip():
            raise ValueError(f"missing declaration: {k}")
    if review["source"] != SOURCE:
        raise ValueError("wrong dataset source")
    for k in ("protocol_commit", "code_commit"):
        if not re.fullmatch(r"[0-9a-f]{40}", review[k]):
            raise ValueError(f"pin exact commit: {k}")
    names = [f"batch{i}.dat" for i in range(1, 11)]
    hashes = review["sha256"]
    if not isinstance(hashes, dict) or set(hashes) != set(names):
        raise ValueError("manifest must include all ten files")
    blobs = {}
    for name in names:
        raw = (directory / name).read_bytes()
        if digest(raw) != hashes[name]:
            raise ValueError(f"hash mismatch: {name}")
        blobs[name] = raw
    batches = {i: parse_batch(blobs[name]) for i, name in enumerate(names, 1)}
    if sum(len(y) for _, y in batches.values()) != 13910:
        raise ValueError("unexpected dataset row count; review required")
    return batches


def feature_sets():
    # Documented UCI 224 order: 2 steady, 3 rising, 3 falling, per sensor.
    rng = np.random.Generator(np.random.PCG64(20261213))
    return {
        "full128": np.arange(128),
        "steady32": np.array([8*s+i for s in range(16) for i in (0, 1)]),
        "rising32": np.array([8*s+i for s in range(16) for i in (2, 3)]),
        "random32": np.sort(rng.choice(128, 32, replace=False)),
    }


def sample_training(batches, target, seed):
    """Uses only pre-target batches; a fresh RNG and no labels in index selection."""
    r_x, r_y = batches[target-1]
    h_x = np.concatenate([batches[i][0] for i in range(1, target-1)])
    h_y = np.concatenate([batches[i][1] for i in range(1, target-1)])
    m = min(200, len(r_x)//4, len(h_x)//2)
    if m < 2:
        raise ValueError("insufficient training records")
    rng = np.random.Generator(np.random.PCG64(seed))
    recent = rng.choice(len(r_x), 2*m, replace=False)
    common, extra = recent[:m], recent[m:]
    old = rng.choice(len(h_x), m, replace=False)
    perm = rng.permutation(m)
    recent_pair = (r_x[recent], r_y[recent])
    inherited = (np.concatenate((r_x[common], h_x[old])),
                 np.concatenate((r_y[common], h_y[old])))
    shuffled = (inherited[0], np.concatenate((r_y[common], h_y[old][perm])))
    samples = {
        "recent-only": recent_pair, "historical-mix": inherited,
        "randomized-history": shuffled, "recent-small": (r_x[common], r_y[common]),
    }
    index_hashes = {k: digest(np.asarray(v, dtype="<i8").tobytes())
                    for k, v in {"common":common, "extra":extra, "old":old, "perm":perm}.items()}
    return m, samples, index_hashes


def fit_predict(x, y, test_x, columns):
    if len(np.unique(y)) < 2:
        raise ValueError("fewer than two training classes")
    model = make_pipeline(StandardScaler(),
        LogisticRegression(C=1.0, penalty="l2", solver="lbfgs", max_iter=1000, tol=1e-4))
    with threadpool_limits(limits=1), warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always", ConvergenceWarning)
        start = perf_counter()
        model.fit(x[:, columns], y)
        fit_seconds = perf_counter() - start
        start = perf_counter()
        pred = model.predict(test_x[:, columns])
        predict_seconds = perf_counter() - start
    return pred, {"fit_seconds": fit_seconds, "predict_seconds": predict_seconds,
                  "training_rows": len(y), "features": len(columns),
                  "converged": not any(issubclass(w.category, ConvergenceWarning) for w in caught),
                  "training_class_counts": {str(k): int((y == k).sum()) for k in LABELS}}


def metrics(y, pred):
    confusion = [[int(((y == a) & (pred == b)).sum()) for b in LABELS] for a in LABELS]
    recall = {str(a): (row[i]/sum(row) if sum(row) else None)
              for i, (a, row) in enumerate(zip(LABELS, confusion))}
    correct = int((y == pred).sum())
    return {"n": len(y), "correct": correct, "accuracy": correct/len(y),
            "risk": 1-correct/len(y),
            "macro_recall_present": float(np.mean([v for v in recall.values() if v is not None])),
            "per_class_recall": recall, "confusion_label_order": list(LABELS),
            "confusion": confusion}


def evaluate_pair(batches, target, seed, columns):
    m, samples, hashes = sample_training(batches, target, seed)
    test_x, test_y = batches[target]
    out = {"target": target, "seed": seed, "m": m, "index_hashes": hashes,
           "conditions": {}, "failures": [], "history_effect": None}
    for name in GROUPS:
        x, y = samples[name]
        try:
            pred, resources = fit_predict(x, y, test_x, columns)
            out["conditions"][name] = {**metrics(test_y, pred), "resources": resources}
        except (ValueError, FloatingPointError) as exc:
            out["failures"].append({"condition": name, "reason": str(exc)})
    if out["failures"]:
        return out
    out["history_effect"] = out["conditions"]["recent-only"]["risk"] - out["conditions"]["historical-mix"]["risk"]
    out["delta_intact_vs_randomized"] = (out["conditions"]["randomized-history"]["risk"]
                                        - out["conditions"]["historical-mix"]["risk"])
    return out


def summarize(rows):
    by_batch = []
    for t in TARGETS:
        group = [r for r in rows if r["target"] == t]
        ok = [r for r in group if r["history_effect"] is not None]
        vals = [r["history_effect"] for r in ok]
        missing = len(group)-len(ok)
        # Preserve the historical all-fitted estimand. Separately report convergence.
        def flags(row):
            return {name: row.get("conditions", {}).get(name, {}).get("resources", {}).get("converged")
                    for name in GROUPS}
        known = [r for r in ok if all(type(v) is bool for v in flags(r).values())]
        converged = [r for r in known if all(flags(r).values())]
        by_batch.append({
            "convergence_unknown_successful_pairs": len(ok)-len(known),
            "fully_converged_pairs": len(converged),
            "nonconverged_successful_pairs": len(known)-len(converged),
            "nonconverged_fits_by_condition": {
                name: sum(flags(r)[name] is False for r in group) for name in GROUPS},
            "unknown_fit_flags_by_condition": {
                name: sum(flags(r)[name] is None for r in group) for name in GROUPS},
            "converged_only_mean_history_effect": float(np.mean([r["history_effect"] for r in converged])) if converged else None,
            "target": t, "successful_pairs": len(ok), "failed_pairs": missing,
            "mean_history_effect": float(np.mean(vals)) if vals else None,
            "mean_intact_vs_randomized": float(np.mean([r["delta_intact_vs_randomized"] for r in ok])) if ok else None,
            "failure_sensitivity_bounds": [(sum(vals)-missing)/len(group), (sum(vals)+missing)/len(group)] if group else None})
    means = [b["mean_history_effect"] for b in by_batch]
    complete = all(m is not None for m in means)
    converged_means = [b["converged_only_mean_history_effect"] for b in by_batch]
    return {
            "equal_batch_converged_only_mean_history_effect": float(np.mean(converged_means)) if all(v is not None for v in converged_means) else None,"batches": by_batch,
            "equal_batch_mean_history_effect": float(np.mean(means)) if complete else None,
            "batch_effect_range": [min(means), max(means)] if complete else None,
            "leave_one_batch_out": [{"omitted":t,"mean":float(np.mean([m for j,m in enumerate(means) if j != i]))}
                                     for i,t in enumerate(TARGETS)] if complete else None,
            "inference": "Descriptive only; overlapping training histories and five target batches."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, required=True, help="reviewed directory of ten batch files")
    p.add_argument("--review-manifest", type=Path, required=True)
    p.add_argument("--exploratory", action="store_true", help="Unreviewed research-only data-drift run")
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    if args.output.exists():
        raise ValueError("refuse to overwrite an existing result")
    info = verify_runtime()
    review = json.loads(args.review_manifest.read_text(encoding="utf-8"))
    batches = load_reviewed_data(args.data, review, exploratory=args.exploratory)
    result = {"result_kind": "archived_data_drift",
              "review_status": "exploratory_unreviewed" if args.exploratory else "review_declared",
              "review_declarations": review, "runtime": info, "energy_joules": None,
              "dataset": SOURCE, "raw_data_redistributed": False,
              "feature_runs": {}, "warning": "Ordinary historical-data drift study, not knowledge continuity. Exploratory amended design."}
    for name, cols in feature_sets().items():
        rows = [evaluate_pair(batches, t, s, cols) for t in TARGETS for s in SEEDS]
        result["feature_runs"][name] = {"indices_zero_based": cols.tolist(),
            "rows": rows, "summary": summarize(rows)}
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    main()
