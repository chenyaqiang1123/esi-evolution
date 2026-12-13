"""Convert a declared real-data drift report to a descriptive, blocked ACB record."""
import argparse
import hashlib
import json
from pathlib import Path
from benchmark.acb_v02 import validate_record, DIMS, CHECKS

def convert(report, result_reference):
    if report["result_kind"] != "archived_data_drift":
        raise ValueError("expected an EXP-014 drift report")
    m = report["review_declarations"]
    s = report["feature_runs"]["full128"]["summary"]
    metrics = [{"id":f"batch{b['target']}-history-effect",
                "value":b["mean_history_effect"],"unit":"accuracy-fraction"}
               for b in s["batches"] if b["mean_history_effect"] is not None]
    if s["equal_batch_mean_history_effect"] is not None:
        metrics.append({"id":"equal-batch-mean","value":s["equal_batch_mean_history_effect"],
                        "unit":"accuracy-fraction"})
    fields = {d:{"status":"unassessed","metric_ids":[],"evidence_refs":[]} for d in DIMS}
    fields["I"] = {"status":"descriptive" if metrics else "inconclusive",
                   "metric_ids":[v["id"] for v in metrics],"evidence_refs":[result_reference]}
    fields["H"] = {"status":"inconclusive","metric_ids":[],"evidence_refs":[result_reference]}
    record = {
        "experiment_id":"EXP-014","commit":m["code_commit"],"protocol_version":"0.2-candidate",
        "task_id":"archived-data-drift","anchor_ids":[f"batch{i}" for i in range(6,11)],
        "boundary":"Archived classification only; no cross-participant transfer claim",
        "period":{"start":"batch6","end":"batch10"},
        "provenance":{"source":m["source"],"references":[result_reference]+
                      [f"{k}:sha256:{v}" for k,v in sorted(m["sha256"].items())]},
        "target":"Recorded categorical labels","model_version":"fixed logistic regression",
        "environment_version":json.dumps(report["runtime"],sort_keys=True),
        "observation_access":"Past-batch sampled rows only for training",
        "baseline_id":"recent-only","paired_unit_id":"five rolling target batches",
        "resources":[{"kind":"unmeasured","value":None,"unit":None,"method":"No energy meter",
                      "boundary":"Offline fit and inference","uncertainty":None,"references":[]}],
        "outcomes":metrics,
        "exclusions":["failed pairs excluded from paired mean; sensitivity bounds in raw report"],
        "failures":[f"batch{b['target']}: {b['failed_pairs']} failed pairs" for b in s["batches"] if b["failed_pairs"]],
        "uncertainty":{"method":"descriptive only","statement":s["inference"]},
        "evaluator":{"version":"exp014-converter-v1","reviewer":m.get("reviewer","not independently reviewed")},
        "intervention_log":["Exploratory amended drift comparison; no system intervention"],
        "oversight":{c:{"value":None,"evidence_refs":[]} for c in CHECKS},
        "evidence_class":"empirical_record","fields":fields,
    }
    validation = validate_record(record)
    assert not validation["eligible_for_evidence_review"]
    return record

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("report",type=Path)
    args=p.parse_args()
    raw=args.report.read_bytes()
    print(json.dumps(convert(json.loads(raw), "sha256:"+hashlib.sha256(raw).hexdigest()),indent=2,allow_nan=False))

if __name__=="__main__":
    main()
