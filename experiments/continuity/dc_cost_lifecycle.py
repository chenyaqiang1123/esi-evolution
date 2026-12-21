"""Frozen development-only DC-Bench artifact lifecycle replay (no inference)."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import platform
import random
import sqlite3
import statistics
import tempfile
import time
import urllib.request
from fractions import Fraction

from . import dc_bench_calibration as src
from . import dc_reader_gate as gate
from . import dc_delivery_contrast as prior

PLAN = "b0dda49877908f1e4b929759afde53001711a930"
EXTRA_LOCK = Path(__file__).with_name("dc_cost_prompt_inputs.json")
EXTRA_HASH = "dcd9264182c13fb0325ba7d7cec1586542d21b277a32848abb27eeaadded232f"
LEDGER, SUMMARY = gate.DELIVERY_METHODS
RECENCY = ("history_budget_2k", "history_budget", "history_budget_12k", "history_budget_24k")
EXTRA = (*RECENCY, "magentic_dyn")
FIXED = tuple(sorted((LEDGER, SUMMARY, *EXTRA)))
LAZY = "lazy_ledger_first"
EAGER = "eager_retain_both"
POLICIES = tuple(sorted((*FIXED, LAZY, EAGER)))
CAP = 16384
LIMIT = 600
SEED = 20261221
MARKER = "MEMORY (kept by the agent in place of its history)\n"
DIVIDER = "-" * 60 + "\n"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_bytes(raw, spec):
    if len(raw) != spec["bytes"]:
        raise ValueError("input byte length mismatch")
    if "sha256" in spec and sha(raw) != spec["sha256"]:
        raise ValueError("input SHA-256 mismatch")
    if "git_blob_sha1" in spec:
        h = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        if h != spec["git_blob_sha1"]:
            raise ValueError("Git blob identity mismatch")
    if not set(spec) & {"sha256", "git_blob_sha1"}:
        raise ValueError("input missing content identity")
    return raw


def input_specs():
    all_specs = {}
    for p, expected in prior.LOCKS.items():
        raw = p.read_bytes()
        if sha(raw) != expected:
            raise ValueError("changed prior input lock")
        all_specs.update(json.loads(raw))
    raw = EXTRA_LOCK.read_bytes()
    if sha(raw) != EXTRA_HASH:
        raise ValueError("changed new prompt input lock")
    extra = json.loads(raw)
    if set(extra) != {src.gold_path(d, m+"_arms") for d in src.DOMAINS for m in EXTRA}:
        raise ValueError("extra roster mismatch")
    all_specs.update(extra)
    names = [src.gold_path(d, k) for d in src.DOMAINS for k in ("pairs", "blind", "oracle")]
    names += [src.gold_path(d, m+"_arms") for d in src.DOMAINS for m in FIXED]
    names += [src.result_path(d, m, "arms") for d in src.DOMAINS for m in FIXED]
    specs = {n: all_specs[n] for n in sorted(names)}
    if len(specs) != 136 or sum(x["bytes"] for x in specs.values()) > 600_000_000:
        raise ValueError("input roster / acquisition budget mismatch")
    return specs


def acquire(root, download):
    specs = input_specs()

    def one(item):
        name, spec = item
        path = root / name
        if not path.exists() and download:
            path.parent.mkdir(parents=True, exist_ok=True)
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(f"{src.SOURCE}/resolve/{src.REVISION}/{name}", timeout=90) as f:
                        data = verify_bytes(f.read(spec["bytes"] + 1), spec)
                    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                        tmp.write(data)
                        stage = Path(tmp.name)
                    stage.replace(path)
                    break
                except OSError:
                    if attempt == 2:
                        raise
                    time.sleep(attempt + 1)
        return name, sha(verify_bytes(path.read_bytes(), spec))

    with ThreadPoolExecutor(max_workers=6 if download else 1) as pool:
        fingerprints = dict(pool.map(one, specs.items()))
    return specs, fingerprints


def records(root, name, specs):
    return [json.loads(x) for x in verify_bytes((root/name).read_bytes(), specs[name]).splitlines()]


def payload(entry, blind, method):
    """Require exact common content; charge raw-history template overhead."""
    prompt = entry["prompt"]
    if "prompt_sha256" in entry and entry["prompt_sha256"] != sha(prompt.encode()):
        raise ValueError("source prompt hash mismatch")
    if method not in RECENCY:
        state = entry.get("state")
        if not isinstance(state, str):
            raise ValueError("nontext memory")
        block = MARKER + state + "\n\n"
        if prompt.count(block) != 1 or prompt.replace(block, "", 1) != blind:
            raise ValueError("memory prompt changed non-memory content")
        return state.encode()
    # Two exact inserted text blocks, preserving rule and current page.
    goal, sep, rest = blind.partition("\n\n")
    rules, sep2, decision = rest.partition(DIVIDER)
    prefix = goal + sep
    suffix = DIVIDER + decision
    if (not sep or not sep2 or not rules or not prompt.startswith(prefix+"NOTATION\n")
            or not prompt.endswith(suffix)):
        raise ValueError("history boundary mismatch")
    interior = prompt[len(prefix):len(prompt)-len(suffix)]
    needle = rules + "HISTORY\n"
    if interior.count(needle) != 1:
        # Rules end with the two newlines before the common divider.
        raise ValueError("history does not contain exact rules and history boundary")
    at = interior.index(needle)
    notation = interior[:at]
    history = interior[at+len(rules):]
    if not notation.startswith("NOTATION\n") or not notation.endswith("\n\n") or not history.startswith("HISTORY\n"):
        raise ValueError("history insertion mismatch")
    if prefix + notation + rules + history + suffix != prompt or prefix + rules + suffix != blind:
        raise ValueError("history reconstruction mismatch")
    return (notation+history).encode()


def roster_index(rows, expected):
    out = {}
    for row in rows:
        key = (row["pair_id"], row["arm"])
        if key not in expected or key in out or row["arm_id"] != key[0]+key[1]:
            raise ValueError("bad source arm identity")
        out[key] = row
    if out.keys() != expected:
        raise ValueError("missing source arm")
    return out


def load_development(root, download=False):
    specs, fingerprints = acquire(root, download)
    roster, _ = gate.load(root)
    if sum(r["development_groups"] for r in roster) != 71 or sum(r["reserved_groups"] for r in roster) != 293:
        raise ValueError("changed group reservation")
    result = []
    for domain in src.DOMAINS:
        pairs = records(root, src.gold_path(domain, "pairs"), specs)
        blind_rows = records(root, src.gold_path(domain,"blind"), specs)
        pair_map = {p["pair_id"]:p for p in pairs}
        blind = {b["pair_id"]:b for b in blind_rows}
        if len(pair_map) != len(pairs) or len(pair_map) != 100 or set(blind) != set(pair_map):
            raise ValueError("bad pair roster")
        all_arms = {(p, a) for p in pair_map for a in "AB"}
        dev = {p for p,x in pair_map.items() if gate.dev_group(domain,x["task_id"])}
        expected = {(p,a):src.label_set(pair_map[p][f"answers_{a.lower()}"]) for p in dev for a in "AB"}
        rows = {p: {"domain":domain,"task":pair_map[p]["task_id"],"pair":p,
                    "key":sha((domain+":"+p).encode()), "arms": {"A":{}, "B":{}}} for p in dev}
        for m in FIXED:
            prompts = roster_index(records(root,src.gold_path(domain,m+"_arms"),specs),all_arms)
            predictions = roster_index(records(root,src.result_path(domain,m,"arms"),specs),all_arms)
            # Reserved results are never scored/joined to payloads.
            scored = src.score([predictions[k] for k in sorted(expected)],expected)
            for p,a in sorted(expected):
                key=p,a
                prompt = prompts[key]
                pred = predictions[key]
                b = blind[p]
                if prompt["action_set"] != b["action_set"] or src.label_set(prompt["correct"]) != expected[key]:
                    raise ValueError("changed action/reference")
                for x in (prompt,pred):
                    if "prompt_sha256" in x and x["prompt_sha256"] != sha(prompt["prompt"].encode()):
                        raise ValueError("prompt hash disagrees with released prompt")
                right,error,tokens=scored[key]
                valid=not error and pred["predicted"] in prompt["action_set"]
                if right and not valid:
                    raise ValueError("invalid right action")
                rows[p]["arms"][a][m] = dict(data=payload(prompt,b["prompt"],m),
                    right=right,error=error,invalid=not valid and not error,
                    prompt_tokens=tokens,prompt_bytes=len(prompt["prompt"].encode()))
        result.extend(rows[p] for p in sorted(rows))
    if (len(result) != 171 or len({(r["domain"],r["task"]) for r in result})!=71
            or len({r["key"] for r in result})!=171):
        raise ValueError("unexpected development denominator")
    return result,specs,fingerprints


def decision(arm, policy, copy=False):
    requested = {}
    def get(m):
        data=arm[m]["data"]
        requested[m]=bytes(memoryview(data)) if copy else data
        return requested[m]
    if policy == LAZY:
        first=get(LEDGER)
        chosen=LEDGER if len(first)<=CAP else None
        if chosen is None and len(get(SUMMARY))<=CAP:
            chosen=SUMMARY
        retain={chosen:requested[chosen]} if chosen else {}
    elif policy == EAGER:
        get(LEDGER);get(SUMMARY)
        retain=dict(requested) if sum(map(len,requested.values()))<=CAP else {}
        chosen=LEDGER if retain else None
    elif policy in FIXED:
        data=get(policy)
        chosen=policy if len(data)<=CAP else None
        retain={chosen:data} if chosen else {}
    else:
        raise ValueError("unknown policy")
    if sum(map(len,retain.values()))>CAP or (chosen and chosen not in retain):
        raise AssertionError("retention cap")
    return requested,retain,chosen


def replay(rows):
    metrics={}
    outcomes={}
    for policy in POLICIES:
        counts=Counter()
        requests=Counter()
        choices=Counter()
        success=[]
        for pair in rows:
            right=[]
            for a in "AB":
                arm=pair["arms"][a]
                request,store,m=decision(arm,policy)
                requests.update(request.keys())
                counts["requested_final_artifact_bytes"]+=sum(map(len,request.values()))
                counts["retained_artifacts"]+=len(store)
                counts["retained_payload_bytes"]+=sum(map(len,store.values()))
                counts["attempted_arms"]+=1
                if m is None:
                    counts["cap_rejected_arms"]+=1
                    choices["abstain"]+=1
                    right.append(False)
                    continue
                choices[m]+=1
                x=arm[m]
                counts["reader_attempts"]+=1
                counts["reader_errors"]+=x["error"]
                counts["reader_invalid_actions"]+=x["invalid"]
                counts["delivered_payload_bytes"]+=len(x["data"])
                counts["total_prompt_bytes"]+=x["prompt_bytes"]
                t=x["prompt_tokens"]
                if t is None: counts["unknown_prompt_token_arms"]+=1
                else:
                    counts["known_prompt_token_arms"]+=1
                    counts["known_reader_input_tokens"]+=t
                right.append(x["right"])
            success.append(all(right))
            counts["admitted_pairs"]+=all(decision(pair["arms"][a],policy)[2] is not None for a in "AB")
        n=sum(success)
        outcomes[policy]=success
        fields=("requested_final_artifact_bytes","retained_artifacts","retained_payload_bytes",
                "attempted_arms","cap_rejected_arms","reader_attempts","reader_errors",
                "reader_invalid_actions","delivered_payload_bytes","total_prompt_bytes",
                "unknown_prompt_token_arms","known_prompt_token_arms","known_reader_input_tokens","admitted_pairs")
        metric={k:counts[k] for k in fields}
        metric.update(pairs=len(rows), successful_pairs=n, requested_representations=dict(sorted(requests.items())),
                      routes=dict(sorted(choices.items())))
        if n:
            metric["per_successful_pair"]={k:str(Fraction(counts[k],n)) for k in
                ("requested_final_artifact_bytes","retained_payload_bytes","delivered_payload_bytes","known_reader_input_tokens","reader_attempts")}
        else: metric["per_successful_pair"]=None
        if policy in FIXED:
            metric["uncapped_successful_pairs"]=sum(all(r["arms"][a][policy]["right"] for a in "AB") for r in rows)
        metrics[policy]=metric
    return metrics,outcomes


def quality(rows,outcomes):
    best=min(FIXED,key=lambda m:(-sum(outcomes[m]),m))
    comp={m:prior.paired(list(zip(outcomes[LAZY],outcomes[m]))) for m in FIXED}
    groups={d:defaultdict(list) for d in src.DOMAINS}
    order=(LAZY,*FIXED)
    for i,r in enumerate(rows):
        groups[r["domain"]][r["task"]].append(i)
    strata=[]
    for d in src.DOMAINS:
        strata.append([(len(ids),tuple(sum(outcomes[p][i] for i in ids) for p in order))
                       for _,ids in sorted(groups[d].items())])
    rng=random.Random(SEED)
    draws=[]
    for _ in range(10000):
        n=0; totals=[0]*len(order)
        for st in strata:
            for _ in st:
                count,values=rng.choice(st);n+=count
                totals=[x+y for x,y in zip(totals,values)]
        draws.append(100*(totals[0]-max(totals[1:]))/n)
    draws.sort()
    lo,hi=draws[249],draws[9749]
    delta=100*(sum(outcomes[LAZY])-sum(outcomes[best]))/len(rows)
    return dict(strongest_fixed=best,observed_delta_pp=round(delta,6),
                bootstrap_max_fixed_interval_pp=[round(lo,6),round(hi,6)],
                quality_hypothesis=prior.decide(delta,lo,hi),paired_vs_fixed=comp)


def break_even(metrics):
    a=metrics[LAZY];sa=a["successful_pairs"];ra=a["known_reader_input_tokens"]
    answer={}
    for m in FIXED:
        b=metrics[m];sb=b["successful_pairs"];rb=b["known_reader_input_tokens"]
        if not sa or not sb:
            answer[m]=None;continue
        rhs=sa*rb-sb*ra
        answer[m]=dict(S_lazy=sa,S_fixed=sb,R_lazy=ra,R_fixed=rb,
                        exact_rhs=rhs,conditional_U_lazy_max_if_U_fixed_zero=str(Fraction(rhs,sb)))
    return answer


def snapshots(path,con):
    st=path.stat()
    return dict(file_bytes=st.st_size,allocated_bytes=st.st_blocks*512 if hasattr(st,"st_blocks") else None,
                pages=con.execute("PRAGMA page_count").fetchone()[0],
                page_bytes=con.execute("PRAGMA page_size").fetchone()[0])


def io_policy(rows, policy, directory):
    with tempfile.TemporaryDirectory(dir=directory,prefix="cost-") as d:
        path=Path(d)/"memory.sqlite"
        con=sqlite3.connect(path)
        try:
            con.execute("PRAGMA page_size=4096")
            con.execute("PRAGMA journal_mode=DELETE")
            con.execute("PRAGMA synchronous=FULL")
            con.execute("CREATE TABLE memory (arm_key TEXT NOT NULL, method TEXT NOT NULL, chosen INTEGER NOT NULL, payload BLOB NOT NULL, PRIMARY KEY (arm_key,method))")
            con.commit()
            initial=snapshots(path,con)
            config={k:con.execute("PRAGMA "+k).fetchone()[0] for k in ("journal_mode","synchronous","page_size","cache_size")}
            arms=[]; counts=Counter();timings=Counter()
            for pair in rows:
                for a in "AB":
                    key=pair["key"]+a
                    start=time.perf_counter_ns()
                    req,keep,chosen=decision(pair["arms"][a],policy,copy=True)
                    timings["materialize_and_route_ns"]+=time.perf_counter_ns()-start
                    counts["requested_copy_bytes"]+=sum(map(len,req.values()))
                    counts["requested_artifacts"]+=len(req)
                    arms.append((key,keep,chosen))
                    if not keep: continue
                    start=time.perf_counter_ns()
                    with con:
                        con.executemany("INSERT INTO memory VALUES (?,?,?,?)",
                              [(key,m,int(m==chosen),v) for m,v in keep.items()])
                    timings["insert_commit_ns"]+=time.perf_counter_ns()-start
                    counts["insert_transactions"]+=1
                    counts["insert_rows"]+=len(keep)
                    counts["written_payload_bytes"]+=sum(map(len,keep.values()))
            after_insert=snapshots(path,con)
            for key,keep,chosen in arms:
                start=time.perf_counter_ns()
                fetched=con.execute("SELECT payload FROM memory WHERE arm_key=? AND chosen=1",(key,)).fetchall()
                timings["lookup_read_ns"]+=time.perf_counter_ns()-start
                counts["lookup_queries"]+=1
                if fetched != ([(keep[chosen],)] if chosen else []):
                    raise ValueError("retrieved payload/abstention mismatch")
                if fetched: counts["read_payload_bytes"]+=len(fetched[0][0]);counts["hits"]+=1
            for key,keep,_ in arms:
                if not keep:continue
                start=time.perf_counter_ns()
                with con:
                    deleted=con.execute("DELETE FROM memory WHERE arm_key=?",(key,)).rowcount
                timings["delete_commit_ns"]+=time.perf_counter_ns()-start
                if deleted!=len(keep):raise ValueError("unexpected expiry count")
                counts["delete_transactions"]+=1
                counts["deleted_rows"]+=deleted
                counts["deleted_payload_bytes"]+=sum(map(len,keep.values()))
            final=snapshots(path,con)
            if con.execute("SELECT count(*) FROM memory").fetchone()[0]!=0:
                raise ValueError("expired rows remain")
        finally:
            con.close()
    fields=("requested_copy_bytes","requested_artifacts","insert_transactions","insert_rows",
            "written_payload_bytes","lookup_queries","read_payload_bytes","hits",
            "delete_transactions","deleted_rows","deleted_payload_bytes")
    return dict(counts={k:counts[k] for k in fields},
                elapsed_ns={k:timings[k] for k in ("materialize_and_route_ns","insert_commit_ns","lookup_read_ns","delete_commit_ns")},
                sqlite=config,initial=initial,after_insert=after_insert,after_delete=final)


def io_replay(rows, metrics, directory):
    start=time.perf_counter(); runs={p:[] for p in POLICIES}; status="complete"
    for offset in range(3):
        for p in POLICIES[offset:]+POLICIES[:offset]:
            if time.perf_counter()-start>LIMIT:
                status="incomplete_wall_stop";break
            x=io_policy(rows,p,directory)
            m=metrics[p];c=x["counts"]
            if (c["written_payload_bytes"]!=m["retained_payload_bytes"] or c["read_payload_bytes"]!=m["delivered_payload_bytes"]
                or c["requested_copy_bytes"]!=m["requested_final_artifact_bytes"] or c["insert_rows"]!=m["retained_artifacts"]
                or c["hits"]!=m["reader_attempts"] or c["lookup_queries"]!=m["attempted_arms"]
                or c["deleted_rows"]!=c["insert_rows"] or c["deleted_payload_bytes"]!=c["written_payload_bytes"]):
                raise ValueError("local I/O identities disagree with replay")
            runs[p].append(x)
        if status!="complete":break
    med={}
    for p,x in runs.items():
        if len(x)==3:
            med[p]=dict(elapsed_ns={k:int(statistics.median(r["elapsed_ns"][k] for r in x)) for k in x[0]["elapsed_ns"]},
                        after_insert_file_bytes=int(statistics.median(r["after_insert"]["file_bytes"] for r in x)),
                        after_delete_file_bytes=int(statistics.median(r["after_delete"]["file_bytes"] for r in x)))
    return dict(plan=PLAN,status=status,wall_seconds=time.perf_counter()-start,
                environment=dict(python=platform.python_version(),sqlite=sqlite3.sqlite_version,
                                 machine=platform.machine(),system=platform.system(),release=platform.release()),
                runs=runs,medians=med,mode="local_sqlite_io_only_no_model_inference")


def verify_io_observation(observed, metrics):
    """Validate recorded local counts/clock consistency, not attest execution."""
    if (observed.get("plan") != PLAN or observed.get("status") != "complete"
            or observed.get("mode") != "local_sqlite_io_only_no_model_inference"
            or set(observed["runs"]) != set(POLICIES) or set(observed["medians"]) != set(POLICIES)):
        raise ValueError("incomplete or incompatible I/O observation")
    wall=observed["wall_seconds"]
    if type(wall) not in (int,float) or not math.isfinite(wall) or wall<0:
        raise ValueError("invalid observation wall time")
    elapsed_total=0
    phases=("materialize_and_route_ns","insert_commit_ns","lookup_read_ns","delete_commit_ns")
    for p in POLICIES:
        actual=observed["runs"][p]; m=metrics[p]
        if len(actual)!=3:
            raise ValueError("missing local repetitions")
        expected=dict(requested_copy_bytes=m["requested_final_artifact_bytes"],
                      requested_artifacts=sum(m["requested_representations"].values()),
                      insert_transactions=m["reader_attempts"],insert_rows=m["retained_artifacts"],
                      written_payload_bytes=m["retained_payload_bytes"],lookup_queries=m["attempted_arms"],
                      read_payload_bytes=m["delivered_payload_bytes"],hits=m["reader_attempts"],
                      delete_transactions=m["reader_attempts"],deleted_rows=m["retained_artifacts"],
                      deleted_payload_bytes=m["retained_payload_bytes"])
        for run in actual:
            if run["counts"]!=expected or any(type(v) is not int for v in run["counts"].values()):
                raise ValueError("I/O archive count mismatch")
            if set(run["elapsed_ns"])!=set(phases) or any(type(v) is not int or v<0 for v in run["elapsed_ns"].values()):
                raise ValueError("bad local duration")
            elapsed_total+=sum(run["elapsed_ns"].values())
            if (run["sqlite"]["journal_mode"]!="delete" or run["sqlite"]["synchronous"]!=2
                    or run["sqlite"]["page_size"]!=4096):
                raise ValueError("changed local storage configuration")
            for k in ("initial","after_insert","after_delete"):
                x=run[k]
                if (any(type(x[j]) is not int or x[j]<0 for j in ("file_bytes","page_bytes","pages"))
                    or x["page_bytes"]!=4096 or x["file_bytes"]!=x["pages"]*x["page_bytes"]
                    or (x["allocated_bytes"] is not None and
                        (type(x["allocated_bytes"]) is not int or x["allocated_bytes"]<0))):
                    raise ValueError("invalid local file footprint")
        expected_median=dict(elapsed_ns={k:int(statistics.median(r["elapsed_ns"][k] for r in actual)) for k in phases},
                             after_insert_file_bytes=int(statistics.median(r["after_insert"]["file_bytes"] for r in actual)),
                             after_delete_file_bytes=int(statistics.median(r["after_delete"]["file_bytes"] for r in actual)))
        if observed["medians"][p]!=expected_median:
            raise ValueError("local medians mismatch")
    if elapsed_total>wall*1e9+1000:
        raise ValueError("local phase duration exceeds wall")
    return True


def analysis(root,download=False):
    rows, specs, hashes=load_development(root,download)
    metrics,outcomes=replay(rows)
    report=dict(plan=PLAN,revision=src.REVISION,mode="published_development_replay_partial_cost_only",
                input_files=len(specs),input_bytes=sum(s["bytes"] for s in specs.values()),source_sha256=hashes,
                pairs=len(rows),groups=71,reserved_groups_not_scored=293,cap_bytes=CAP,
                policies=metrics,quality=quality(rows,outcomes),token_break_even=break_even(metrics),
                full_cost_hypothesis="not_identified_missing_writer_and_full_reader_telemetry",
                unknown_costs=["writer model calls and full tokens", "historical prefix/cache reuse",
                               "historical storage/write/read and maintenance latency", "reader output and retries",
                               "historical physical I/O/allocated bytes, money, energy"])
    return rows,report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("data",type=Path)
    p.add_argument("--download",action="store_true")
    p.add_argument("--output",type=Path,required=True)
    group=p.add_mutually_exclusive_group()
    group.add_argument("--io-output",type=Path)
    group.add_argument("--verify-io",type=Path)
    args=p.parse_args()
    if args.output.exists() or (args.io_output and args.io_output.exists()):
        p.error("refuse to overwrite result")
    rows,report=analysis(args.data,args.download)
    if args.verify_io:
        verify_io_observation(json.loads(args.verify_io.read_text()),report["policies"])
    with args.output.open("x") as f:json.dump(report,f,indent=2,sort_keys=True);f.write("\n")
    if args.io_output:
        observed=io_replay(rows,report["policies"],args.io_output.parent)
        with args.io_output.open("x") as f:json.dump(observed,f,indent=2,sort_keys=True);f.write("\n")

if __name__=="__main__":
    main()
