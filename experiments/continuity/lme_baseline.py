"""Storage-budget retrieval calibration on official LongMemEval-S; not QA."""
import argparse
from collections import Counter, defaultdict
import hashlib
import heapq
import json
import math
from pathlib import Path
import re
import time
import zlib

BUDGETS = (8192, 32768, 131072)
DELIVERY = 8192
SOURCE_SHA256 = "d6f21ea9d60a0d56f34a05b609c79c88a451d2ae03597821ea3d5a9678c3a442"
TOKEN = re.compile(r"\w+", re.UNICODE)


def tokens(text):
    return TOKEN.findall(text.casefold())


def wire(rows):
    return json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def encode(rows):
    return zlib.compress(wire(rows), level=6)


def decode(payload):
    return json.loads(zlib.decompress(payload))


def separate(record):
    """Only ordinal IDs cross the boundary; source IDs and labels stay in evaluator."""
    ids = record["haystack_session_ids"]
    dates = record["haystack_dates"]
    sessions = record["haystack_sessions"]
    if not len(ids) == len(dates) == len(sessions):
        raise ValueError("session metadata mismatch")
    gold = set(record["answer_session_ids"])
    if not gold <= set(ids):
        raise ValueError("unknown evidence session")
    rows, marked = [], set()
    for i, session in enumerate(sessions):
        for j, turn in enumerate(session):
            rows.append([i, j, dates[i], turn["role"], turn["content"]])
            if turn.get("has_answer") is True:
                marked.add((i, j))
    return rows, gold, marked


def salience_order(rows):
    counts = [Counter(tokens(row[4])) for row in rows]
    df = Counter(term for c in counts for term in c)
    n = len(rows)
    scores = [
        sum((1 + math.log(freq)) * math.log(1 + n / df[term])
            for term, freq in c.items()) / math.sqrt(max(1, sum(c.values())))
        for c in counts
    ]
    return sorted(range(n), key=lambda i: (-scores[i], i))


def coverage_order(rows):
    # Interleave high-salience whole turns across sessions to reduce concentration.
    groups = defaultdict(list)
    for i in salience_order(rows):
        groups[rows[i][0]].append(i)
    order = list(groups)
    return [g[k] for k in range(max(map(len, groups.values()), default=0))
            for sid in order if k < len(g := groups[sid])]


def density_order(rows):
    """Conventional greedy weighted term coverage per estimated compressed byte.

    Query/label independent. Singleton compressed sizes are approximate marginal
    costs; pack() independently enforces the actual serialized archive ceiling.
    """
    terms = [set(tokens(row[4])) for row in rows]
    df = Counter(term for distinct in terms for term in distinct)
    weights = {t: math.log(1 + len(rows) / count) for t, count in df.items()}
    costs = [max(1, len(encode([row])) - len(encode([]))) for row in rows]
    covered = set()

    def priority(i):
        return (-math.fsum(weights[t] for t in sorted(terms[i] - covered)) / costs[i], i)

    # Lazy greedy: a previously computed gain is an upper bound; recompute
    # before selecting. Tie-break by ordinal to make ranking reproducible.
    heap = [priority(i) for i in range(len(rows))]
    heapq.heapify(heap)
    chosen = []
    while heap:
        _, i = heapq.heappop(heap)
        current = priority(i)
        if heap and current > heap[0]:
            heapq.heappush(heap, current)
            continue
        chosen.append(i)
        covered.update(terms[i])
    return chosen


def pack(rows, order, budget):
    # The prefix is frozen before the query is visible. Search for a fitting prefix;
    # compressed size need not be monotonic, so this is not claimed optimal.
    order = list(order)
    chosen = lambda k: sorted((rows[i] for i in order[:k]), key=lambda r: (r[0], r[1]))
    empty = encode([])
    if len(empty) > budget:
        raise ValueError("budget too small for empty artifact")
    lo, hi, best = 0, len(order), empty
    while lo <= hi:
        mid = (lo + hi) // 2
        trial = encode(chosen(mid))
        if len(trial) <= budget:
            best = trial
            lo = mid + 1
        else:
            hi = mid - 1
    assert len(best) <= budget
    return best


def rank(rows, query, reader):
    q = Counter(tokens(query))
    docs = [Counter(tokens(r[4])) for r in rows]
    n = len(docs)
    df = Counter(t for d in docs for t in d)
    avg = sum(sum(d.values()) for d in docs) / max(1, n)
    scores = []
    for d in docs:
        if reader == "bm25":
            score = sum(math.log(1 + (n - df[t] + .5) / (df[t] + .5)) *
                        d[t] * 2.2 / (d[t] + 1.2 * (.25 + .75 * sum(d.values()) / max(1, avg)))
                        for t in q if d[t])
        elif reader == "tfidf":
            idf = lambda t: math.log((n + 1) / (df[t] + 1)) + 1
            score = sum(q[t] * d[t] * idf(t)**2 for t in q if d[t])
            score /= max(1e-12, math.sqrt(sum((v * idf(t))**2 for t, v in d.items())) *
                         math.sqrt(sum((v * idf(t))**2 for t, v in q.items())))
        else:
            raise ValueError("unknown reader")
        scores.append(score)
    return [rows[i] for i in sorted(range(n), key=lambda i: (-scores[i], i)) if scores[i] > 0]


def deliver(ranked, limit=DELIVERY):
    chosen = []
    for row in ranked:
        if len(wire(chosen + [row])) <= limit:
            chosen.append(row)
    return chosen


def recall(gold, returned):
    return len(gold & returned) / len(gold) if gold else None


def evaluate(record, budgets=BUDGETS):
    rows, gold_sessions, gold_turns = separate(record)
    artifacts = []
    start = time.perf_counter()
    full = encode(rows)
    artifacts.append(("full", None, full, time.perf_counter() - start))
    artifacts.append(("reset", None, encode([]), 0.0))
    for policy, order_fn in (("recency", lambda r: reversed(range(len(r)))),
                             ("salience", salience_order), ("coverage", coverage_order),
                             ("density", density_order)):
        start = time.perf_counter()
        order = list(order_fn(rows))
        order_time = time.perf_counter() - start
        for budget in budgets:
            start = time.perf_counter()
            archive = pack(rows, order, budget)
            artifacts.append((policy, budget, archive, order_time + time.perf_counter() - start))
    results = []
    for policy, budget, archive, encode_s in artifacts:
        for reader in ("bm25", "tfidf"):
            # Independent decode/index per reader, never given source history/query labels.
            start = time.perf_counter()
            restored = decode(archive)
            received = deliver(rank(restored, record["question"], reader))
            elapsed = time.perf_counter() - start
            keys = lambda seq: {(r[0], r[1]) for r in seq}
            results.append({
                "question_id": record["question_id"], "question_type": record["question_type"],
                "policy": policy, "budget": budget, "reader": reader,
                "bytes": len(archive), "delivery_bytes": len(wire(received)),
                "retained_turns": len(restored), "source_turns": len(rows),
                "stored_evidence_turn_recall": recall(gold_turns, keys(restored)),
                "retrieved_evidence_turn_recall": recall(gold_turns, keys(received)),
                "retrieved_evidence_session_recall": recall(
                    gold_sessions, {record["haystack_session_ids"][r[0]] for r in received}),
                "duplicate_session_occurrences": len(record["haystack_session_ids"]) -
                    len(set(record["haystack_session_ids"])),
                "encode_seconds": encode_s, "decode_rank_delivery_seconds": elapsed,
            })
    return results


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--smoke", action="store_true", help="run only first 2 supplied records; no inference")
    args = p.parse_args()
    raw = args.dataset.read_bytes()
    if not args.smoke and hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        p.error("source digest differs from pinned cleaned S file")
    data = json.loads(raw)
    if not args.smoke and (len(data) != 500 or len({r["question_id"] for r in data}) != 500):
        p.error("expected 500 distinct instances in the official cleaned S release")
    # Fixed development subset; remainder reserved, no outcome-based selection.
    ordered = sorted(data, key=lambda r: hashlib.sha256(r["question_id"].encode()).digest())
    candidates = data[:2] if args.smoke else ordered[:80]
    eligible = [r for r in candidates if not r["question_id"].endswith("_abs")]
    result = []
    for i, record in enumerate(eligible):
        result.extend(evaluate(record))
        print(f"{i + 1}/{len(eligible)}", flush=True)
    payload = {"source_sha256": hashlib.sha256(raw).hexdigest(),
               "source_count": len(data), "mode": "smoke" if args.smoke else "calibration_only",
               "selected_count": len(candidates), "eligible_count": len(eligible),
               "reserved_count": None if args.smoke else len(data) - len(candidates),
               "budgets": BUDGETS, "delivery_budget": DELIVERY,
               "rows": result}
    args.output.write_bytes(wire(payload))


if __name__ == "__main__":
    main()
