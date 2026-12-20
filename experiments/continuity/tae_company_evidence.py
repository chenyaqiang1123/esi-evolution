"""Reanalyse pinned public TAE-Bench results; observations, not ESI causality."""
import argparse
from collections import defaultdict
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import random
import statistics

REVISION = "49eab40a97561740b8590a7b8e672ab584dad2cc"
SOURCE = "https://github.com/SeerRay-Lab/TAE-Bench"
PER_TASK_SHA256 = "23c97f74d63e32542add6345907112b68164452c05b59792292f7cfce87b0b27"
SUMMARY_SHA256 = "6b75c3aa620091712a5603c5db8b9a2817de53259b7c1e3ce4f0e32bdf815fc8"
FAMILIES = {"DeepSeek": "DeepSeek", "MiniMax": "MiniMax", "Kimi": "Moonshot", "Gemini": "Google"}
BOOTSTRAP_REPS = 2000
BOOTSTRAP_SEED = 20261220


def read_pinned(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"input SHA-256 mismatch: {path.name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def provider(model):
    matches = [v for k, v in FAMILIES.items() if model.startswith(k)]
    if len(matches) > 1:
        raise ValueError("ambiguous provider")
    return matches[0] if matches else None


def normalize(rows):
    by_model = defaultdict(dict)
    task_meta = {}
    for r in rows:
        m, task = r["model"], r["task"]
        if task in by_model[m]:
            raise ValueError("duplicate model-task row")
        meta = tuple(r[k] for k in ("task_type", "domain", "subdomain"))
        if task in task_meta and task_meta[task] != meta:
            raise ValueError("inconsistent task metadata")
        task_meta[task] = meta
        solved, steps = int(r["solved"]), int(r["steps"])
        eir = None if not r["effective_rate"] else float(r["effective_rate"])
        if solved not in (0,1) or steps < 0 or (eir is not None and (not math.isfinite(eir) or not 0 <= eir <= 1)):
            raise ValueError("invalid metric")
        by_model[m][task] = {"solved": solved, "steps": steps, "eir": eir}
    if not by_model or any(set(x) != set(task_meta) for x in by_model.values()):
        raise ValueError("incomplete task matrix")
    return by_model, task_meta


def one_summary(rows, tasks):
    rr = [rows[t] for t in tasks]
    if not rr:
        raise ValueError("empty subset")
    solved = [r for r in rr if r["solved"]]
    eir = [r["eir"] for r in solved if r["eir"] is not None]
    return {"n": len(rr), "solved":len(solved), "accuracy":len(solved)/len(rr),
            "mean_steps":statistics.mean(r["steps"] for r in rr),
            "eir_success_mean":statistics.mean(eir) if eir else None, "eir_success_n":len(eir),
            "calls_per_success_including_failed_runs":sum(r["steps"] for r in rr)/len(solved) if solved else None}


def crosscheck(per, task_meta, summary):
    subs = {"teb191":sorted(task_meta),
            "routine":sorted(t for t,x in task_meta.items() if x[0]=="routine"),
            "strategic":sorted(t for t,x in task_meta.items() if x[0]=="strategic")}
    found = {}
    for row in summary:
        key = row["model"], row["set"]
        if key in found or key[0] not in per or key[1] not in subs:
            raise ValueError("summary key mismatch")
        a = one_summary(per[key[0]],subs[key[1]])
        if int(row["tasks"])!=a["n"] or int(row["correct"])!=a["solved"]:
            raise ValueError(f"summary counts mismatch {key}")
        # Source EIR is rounded to four decimals at per-task level,
        # so permit documented rounding twice, not an arbitrary tolerance.
        if abs(float(row["accuracy"])-a["accuracy"])>0.000051:
            raise ValueError(f"summary accuracy mismatch {key}")
        if abs(float(row["mean_steps"])-a["mean_steps"])>0.005001:
            raise ValueError(f"summary step mismatch {key}")
        if a["eir_success_mean"] is not None and abs(float(row["effective_rate"])-a["eir_success_mean"])>0.000101:
            raise ValueError(f"summary EIR mismatch {key}")
        found[key] = row
    if len(found)!=len(per)*len(subs):
        raise ValueError("incomplete summary")
    return found, subs


def percentile(sorted_values, fraction):
    pos = fraction*(len(sorted_values)-1)
    lower = int(pos)
    upper = min(lower+1,len(sorted_values)-1)
    return sorted_values[lower]+(pos-lower)*(sorted_values[upper]-sorted_values[lower])


def paired_stats(values, seed):
    if not values:
        return {"n":0,"mean":None,"median":None,"task_resampling_95":None}
    rng = random.Random(seed)
    n = len(values)
    draws = sorted(sum(rng.choice(values) for _ in range(n))/n for _ in range(BOOTSTRAP_REPS))
    return {"n":n,"mean":statistics.mean(values),"median":statistics.median(values),
            "task_resampling_95":[percentile(draws,.025),percentile(draws,.975)]}


def pair_result(per, a, b, tasks):
    common = [t for t in tasks if per[a][t]["solved"] and per[b][t]["solved"]]
    only_a = sum(per[a][t]["solved"] and not per[b][t]["solved"] for t in tasks)
    only_b = sum(per[b][t]["solved"] and not per[a][t]["solved"] for t in tasks)
    step = [per[a][t]["steps"]-per[b][t]["steps"] for t in common]
    eir = [per[a][t]["eir"]-per[b][t]["eir"] for t in common if per[a][t]["eir"] is not None and per[b][t]["eir"] is not None]
    seed = int(hashlib.sha256(f"{BOOTSTRAP_SEED}:{a}:{b}".encode()).hexdigest()[:16],16)
    return {"a":a,"b":b,"both_solved":len(common),"a_only_solved":only_a,"b_only_solved":only_b,
            "neither_solved":len(tasks)-len(common)-only_a-only_b,
            "step_a_minus_b_on_common_success":paired_stats(step,seed),
            "eir_a_minus_b_on_common_success":paired_stats(eir,seed+1)}


def pareto(models, resource_key):
    return sorted(m["model"] for m in models if not any(
        n["accuracy"]>=m["accuracy"] and n[resource_key]<=m[resource_key]
        and (n["accuracy"]>m["accuracy"] or n[resource_key]<m[resource_key])
        for n in models))


def analyse(per_rows, summary_rows):
    per, task_meta = normalize(per_rows)
    if len(per)!=27 or len(task_meta)!=191 or len(per_rows)!=5157:
        raise ValueError("unexpected published matrix dimensions")
    summary, subs = crosscheck(per,task_meta,summary_rows)
    if len(subs["routine"])!=148 or len(subs["strategic"])!=43:
        raise ValueError("unexpected task strata")
    chosen = sorted(m for m in per if provider(m))
    if len(chosen)!=8:
        raise ValueError("unexpected selected model count")
    models = []
    for m in chosen:
        a = one_summary(per[m],subs["teb191"])
        r = summary[m,"teb191"]
        mean_tokens = int(r["mean_tokens"])
        if mean_tokens <= 0:
            raise ValueError("invalid aggregate token count")
        a.update({"model":m,"provider":provider(m),"reported_mean_tokens_all_runs":mean_tokens,
                  "approx_tokens_per_success_including_failed_runs":mean_tokens*a["n"]/a["solved"],
                  "routine":one_summary(per[m],subs["routine"]),
                  "strategic":one_summary(per[m],subs["strategic"])})
        models.append(a)
    pairs = [pair_result(per,a,b,subs["teb191"]) for a,b in itertools.combinations(chosen,2)]
    common = [t for t in subs["teb191"] if all(per[m][t]["solved"] for m in chosen)]
    common_stats = [{"model":m,"n":len(common),"mean_steps":statistics.mean(per[m][t]["steps"] for t in common) if common else None,
                     "mean_eir":statistics.mean([per[m][t]["eir"] for t in common if per[m][t]["eir"] is not None]) if any(per[m][t]["eir"] is not None for t in common) else None,
                     "eir_n":sum(per[m][t]["eir"] is not None for t in common)} for m in chosen]
    return {"mode":"external_observational_evidence_not_esi_causality","source":SOURCE,"revision":REVISION,
            "per_task_sha256":PER_TASK_SHA256,"summary_sha256":SUMMARY_SHA256,
            "all_models":len(per),"tasks":len(task_meta),"all_rows":len(per_rows),
            "selected_models":len(chosen),"selected_rows":len(chosen)*len(task_meta),
            "routine_tasks":len(subs["routine"]),"strategic_tasks":len(subs["strategic"]),
            "bootstrap_reps":BOOTSTRAP_REPS,"bootstrap_seed":BOOTSTRAP_SEED,
            "models":models,"pairwise":pairs,"all_eight_common_success_n":len(common),
            "all_eight_common_success":common_stats,
            "pareto_accuracy_vs_reported_mean_tokens":pareto(models,"reported_mean_tokens_all_runs"),
            "pareto_accuracy_vs_mean_tool_calls":pareto(models,"mean_steps")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("per_task",type=Path)
    p.add_argument("summary",type=Path)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    result=analyse(read_pinned(args.per_task,PER_TASK_SHA256),read_pinned(args.summary,SUMMARY_SHA256))
    args.output.write_text(json.dumps(result,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n")
    for m in result["models"]:
        print(m["model"],f'{m["solved"]}/{m["n"]}',f'{m["mean_steps"]:.2f}',m["reported_mean_tokens_all_runs"],f'{m["eir_success_mean"]:.4f}')
    print("all eight solved",result["all_eight_common_success_n"],"paired comparisons",len(result["pairwise"]),
          "token Pareto",result["pareto_accuracy_vs_reported_mean_tokens"])


if __name__=="__main__":
    main()
