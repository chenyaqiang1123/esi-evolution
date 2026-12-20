"""Fixed extractive QA calibration on the same LongMemEval-S development split."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import time
import unicodedata

from . import lme_baseline as lme

MODEL_REV = "7c9f69b7e6228375169a4553bcfa6639152e3a69"
MODEL_SHA256 = "4db70e7a019e32bf652fb9d30a5c24d18b6949fae2f1dd00d9fe6d43052b77cd"
TOKENIZER_GIT_BLOB = "9ea94f7c863d744928853a0cef77f4c068fed4ac"
TYPES = {"single-session-user", "single-session-assistant", "knowledge-update"}
QA_BUDGETS = (32768, 131072)
MAX_LENGTH, STRIDE, MAX_WINDOWS, MAX_SPAN = 384, 96, 10, 32
LEXICAL = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def normalize(s):
    # Preserve punctuation, signs, decimal points and articles for strict EM.
    return " ".join(unicodedata.normalize("NFC", s).casefold().split())


def lexical(s):
    return LEXICAL.findall(normalize(s))


def score(prediction, answer):
    p, a = normalize(prediction), normalize(answer)
    if not a:
        raise ValueError("empty reference")
    pt, at = lexical(p), lexical(a)
    overlap = sum((Counter(pt) & Counter(at)).values())
    f1 = 2 * overlap / (len(pt) + len(at)) if pt and at else 0.0
    return {"exact_match": int(p == a), "lexical_f1": f1}


def span_present(answer, rows):
    needle = lexical(answer)
    if not needle:
        return False
    for row in rows:
        seq = lexical(row[4])
        if any(seq[i:i+len(needle)] == needle for i in range(len(seq)-len(needle)+1)):
            return True
    return False


def render(rows):
    return "\n".join(f"[{r[2]}] {r[3]}: {r[4]}" for r in rows)


def git_blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


class OnnxReader:
    def __init__(self, model_path, tokenizer_path):
        # Optional isolated QA dependencies; core ESI remains stdlib-only.
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer
        import tokenizers
        self.np = np
        self.runtime = {"numpy": np.__version__, "onnxruntime": ort.__version__,
                        "tokenizers": tokenizers.__version__}
        if hashlib.sha256(model_path.read_bytes()).hexdigest() != MODEL_SHA256:
            raise ValueError("model digest mismatch")
        if git_blob_sha(tokenizer_path.read_bytes()) != TOKENIZER_GIT_BLOB:
            raise ValueError("tokenizer git blob mismatch")
        self.tokenizer = Tokenizer.from_file(str(tokenizer_path))
        self.tokenizer.enable_truncation(max_length=MAX_LENGTH, stride=STRIDE, strategy="only_second")
        self.pad = self.tokenizer.token_to_id("<pad>")
        if self.pad is None:
            raise ValueError("missing pad token")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = ort.InferenceSession(str(model_path), sess_options=options,
                                            providers=["CPUExecutionProvider"])
        self.input_names = {i.name for i in self.session.get_inputs()}
        if not {"input_ids", "attention_mask"} <= self.input_names or not self.input_names <= {
                "input_ids", "attention_mask", "token_type_ids"}:
            raise ValueError(f"unexpected model inputs: {self.input_names}")
        if not {"start_logits", "end_logits"} <= {x.name for x in self.session.get_outputs()}:
            raise ValueError("unexpected model outputs")

    def read(self, question, rows):
        if not rows:
            return "", {"windows": 0, "input_tokens": 0, "padded_token_slots": 0,
                         "window_cap_reached": False}
        context = render(rows)
        e = self.tokenizer.encode(question, context)
        all_windows = [e, *e.overflowing]
        windows = all_windows[:MAX_WINDOWS]
        width = max(len(w.ids) for w in windows)
        np = self.np
        batch = {
            "input_ids": np.asarray([w.ids + [self.pad]*(width-len(w.ids)) for w in windows], dtype=np.int64),
            "attention_mask": np.asarray([w.attention_mask + [0]*(width-len(w.ids)) for w in windows], dtype=np.int64),
            "token_type_ids": np.asarray([w.type_ids + [0]*(width-len(w.ids)) for w in windows], dtype=np.int64),
        }
        starts, ends = self.session.run(["start_logits","end_logits"],
                                         {k: batch[k] for k in self.input_names})
        best_score, prediction = 0.0, ""
        for w, start, end in zip(windows, starts, ends):
            seq = w.sequence_ids
            offsets = w.offsets
            null = float(start[0] + end[0])
            pos = [i for i,s in enumerate(seq) if s == 1 and offsets[i][1] > offsets[i][0]]
            # Context positions must belong to the same contiguous window.
            for j, p in enumerate(pos):
                candidates = pos[j:j+MAX_SPAN]
                q = max(candidates, key=lambda k: float(end[k]))
                gain = float(start[p] + end[q]) - null
                lo, hi = offsets[p][0], offsets[q][1]
                if gain > best_score and 0 <= lo < hi <= len(context):
                    best_score, prediction = gain, context[lo:hi].strip()
        return prediction, {"windows":len(windows), "input_tokens":sum(len(w.ids) for w in windows),
                            "padded_token_slots": len(windows)*width,
                            "window_cap_reached":len(all_windows)>MAX_WINDOWS}


def conditions(rows, question, marked):
    """Normal arms use only history and question. Oracle is labelled separately."""
    normal = [("reset", None, lme.encode([])), ("full", None, lme.encode(rows))]
    for policy, order in (("recency", list(reversed(range(len(rows))))),
                          ("density", lme.density_order(rows))):
        for budget in QA_BUDGETS:
            normal.append((policy, budget, lme.pack(rows, order, budget)))
    for policy, cap, archive in normal:
        restored = lme.decode(archive)
        delivered = lme.deliver(lme.rank(restored, question, "tfidf"))
        yield policy, cap, len(archive), delivered
    # Ideal diagnostic only; never compare as a fair method.
    gold_rows = [r for r in rows if (r[0], r[1]) in marked]
    yield "oracle_marked_turns", None, len(lme.encode(gold_rows)), lme.deliver(gold_rows)


def evaluate(record, reader):
    rows, _, marked = lme.separate(record)
    reference = record["answer"]
    if not isinstance(reference, str) or not normalize(reference):
        raise ValueError("unsupported reference")
    gold_span = span_present(reference, [r for r in rows if (r[0],r[1]) in marked])
    out = []
    for policy, cap, stored, delivered in conditions(rows,record["question"],marked):
        begin = time.perf_counter()
        prediction, cost = reader.read(record["question"], delivered)
        seconds = time.perf_counter()-begin
        metrics = score(prediction,reference)
        # Evaluator only. No answer, dialogue or predicted span is archived.
        out.append({"question_id":record["question_id"],"question_type":record["question_type"],
                    "policy":policy,"budget":cap,"storage_bytes":stored,"delivery_bytes":len(lme.wire(delivered)),
                    "gold_span_in_marked_turns":gold_span,
                    "gold_span_in_delivery":span_present(reference, delivered),
                    "retrieved_evidence_turn_recall":lme.recall(marked,{(r[0],r[1]) for r in delivered}),
                    "abstained":not bool(normalize(prediction)), **metrics, **cost, "reader_seconds":seconds})
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset",type=Path)
    parser.add_argument("--model",type=Path,required=True)
    parser.add_argument("--tokenizer",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    raw=args.dataset.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=lme.SOURCE_SHA256:
        parser.error("dataset digest mismatch")
    data=json.loads(raw)
    if len(data)!=500 or len({r["question_id"] for r in data})!=500:
        parser.error("expected 500 distinct cases")
    dev=sorted(data,key=lambda r:hashlib.sha256(r["question_id"].encode()).digest())[:80]
    eligible=[r for r in dev if not r["question_id"].endswith("_abs") and r["question_type"] in TYPES]
    del data, raw, dev
    reader=OnnxReader(args.model,args.tokenizer)
    results, unscorable=[],[]
    for i,r in enumerate(eligible):
        if not isinstance(r["answer"],str) or not normalize(r["answer"]):
            unscorable.append({"question_id":r["question_id"],"question_type":r["question_type"],
                               "reason":"not a non-empty string reference"})
        else:
            results.extend(evaluate(r,reader))
        print(f"{i+1}/{len(eligible)}",flush=True)
    payload={"mode":"dev_extract_qa_calibration","source_sha256":lme.SOURCE_SHA256,"selected_count":80,
             "reserved_count":420,"eligible_count":len(eligible),"scored_count":len(eligible)-len(unscorable),
             "unscorable":unscorable,"question_types":sorted(TYPES),
             "model_revision":MODEL_REV,"model_sha256":MODEL_SHA256,"tokenizer_git_blob":TOKENIZER_GIT_BLOB,
             "runtime":reader.runtime,"retriever":"tfidf","storage_budgets":QA_BUDGETS,
             "delivery_budget":lme.DELIVERY,"max_length":MAX_LENGTH,"max_windows":MAX_WINDOWS,"max_span":MAX_SPAN,
             "rows":results}
    args.output.write_bytes(lme.wire(payload))


if __name__=="__main__":
    main()
