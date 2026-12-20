"""Fixed generative-reader calibration on the existing 80 development IDs."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from . import lme_baseline as lme
from . import lme_qa as qa

REV = "c6a1b98a4a35e1063d88edaceef4dc52cf3b2784"
ENCODER_SHA = "ea3f6bf594f5e4133311a59d54d3471ae2440bbe613bca398248c2bd32a5b6ec"
DECODER_SHA = "da32795e448c704c40a9bfd52eb0aefb3cd976555d0747ed0227c6653bad0410"
TOKENIZER_BLOB = "188313c03c392a12933ea908d0a8b73b043236aa"
MAX_INPUT = 2048
MAX_OUTPUT = 48
POLICIES = ("reset", "full", "oracle_marked_turns")


def reference_text(answer):
    # Strings + JSON integers only. Booleans are not integer answers.
    if type(answer) is int:
        return str(answer)
    if isinstance(answer, str) and qa.normalize(answer):
        return answer
    raise ValueError("unsupported reference")


def prompt(question, rows):
    history = qa.render(rows) if rows else "(no history)"
    return ("Answer the question using the conversation history below. "
            "Give only the short answer. If the answer is not supported "
            "by the history, reply unknown.\n"
            f"Conversation history:\n{history}\nQuestion: {question}\nAnswer:")


def select_rows(question, rows, encode):
    """Remove tail whole turns until prompt fits; question is never truncated."""
    kept = list(rows)
    while True:
        ids = encode(prompt(question, kept))
        if len(ids) <= MAX_INPUT:
            return kept, ids
        if not kept:
            raise ValueError("question exceeds reader token ceiling")
        kept.pop()


def conditions(rows, question, marked):
    # Question-independent storage; fixed rank over full history.
    yield "reset", len(lme.encode([])), []
    full = lme.encode(rows)
    yield "full", len(full), lme.deliver(lme.rank(lme.decode(full), question, "tfidf"))
    # Diagnostic only, with the same delivery ceilings.
    gold = [r for r in rows if (r[0], r[1]) in marked]
    yield "oracle_marked_turns", len(lme.encode(gold)), lme.deliver(gold)


class FlanReader:
    def __init__(self, encoder, decoder, tokenizer):
        import numpy as np
        import onnxruntime as ort
        import tokenizers
        from tokenizers import Tokenizer
        self.np = np
        for p, expected in ((encoder, ENCODER_SHA), (decoder, DECODER_SHA)):
            if hashlib.sha256(p.read_bytes()).hexdigest() != expected:
                raise ValueError(f"{p.name}: model digest mismatch")
        if qa.git_blob_sha(tokenizer.read_bytes()) != TOKENIZER_BLOB:
            raise ValueError("tokenizer digest mismatch")
        self.tokenizer = Tokenizer.from_file(str(tokenizer))
        self.tokenizer.no_truncation()
        self.tokenizer.no_padding()
        self.pad = self.tokenizer.token_to_id("<pad>")
        self.eos = self.tokenizer.token_to_id("</s>")
        if (self.pad, self.eos) != (0, 1):
            raise ValueError("unexpected special token IDs")
        options = ort.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.encoder = ort.InferenceSession(str(encoder), sess_options=options, providers=["CPUExecutionProvider"])
        self.decoder = ort.InferenceSession(str(decoder), sess_options=options, providers=["CPUExecutionProvider"])
        if {x.name for x in self.encoder.get_inputs()} != {"input_ids", "attention_mask"}:
            raise ValueError("unexpected encoder inputs")
        if {x.name for x in self.decoder.get_inputs()} != {"input_ids", "encoder_hidden_states", "encoder_attention_mask"}:
            raise ValueError("unexpected decoder inputs")
        if "last_hidden_state" not in {x.name for x in self.encoder.get_outputs()} or "logits" not in {x.name for x in self.decoder.get_outputs()}:
            raise ValueError("unexpected model outputs")
        self.runtime = {"numpy": np.__version__, "onnxruntime": ort.__version__, "tokenizers": tokenizers.__version__}

    def read(self, question, rows):
        kept, ids = select_rows(question, rows, lambda s: self.tokenizer.encode(s).ids)
        np = self.np
        inputs = np.array([ids], dtype=np.int64)
        attention = np.ones_like(inputs)
        hidden, = self.encoder.run(["last_hidden_state"], {"input_ids":inputs, "attention_mask":attention})
        # Greedy decoding with full prefix, deliberately no KV reuse between requests.
        output = [self.pad]
        decoder_slots = 0
        for _ in range(MAX_OUTPUT):
            decoder_slots += len(output)
            logits, = self.decoder.run(["logits"], {"input_ids":np.array([output],dtype=np.int64),
                 "encoder_hidden_states":hidden,"encoder_attention_mask":attention})
            token = int(logits[0,-1].argmax())
            output.append(token)
            if token == self.eos:
                break
        prediction = self.tokenizer.decode(output[1:], skip_special_tokens=True).strip()
        return prediction, kept, {"input_tokens":len(ids),"generated_tokens":len(output)-1,
             "decoder_token_slots":decoder_slots,"output_cap_reached":output[-1]!=self.eos,
             "dropped_turns":len(rows)-len(kept)}


def evaluate(record, reader):
    rows, _, marked = lme.separate(record)
    reference = reference_text(record["answer"])
    out = []
    for policy, stored, delivered in conditions(rows, record["question"], marked):
        begin = time.perf_counter()
        prediction, received, cost = reader.read(record["question"], delivered)
        seconds = time.perf_counter()-begin
        # Never persist source text, prediction, or references.
        out.append({"question_id":record["question_id"],"question_type":record["question_type"],
                    "reference_type":"integer" if type(record["answer"]) is int else "string",
                    "policy":policy,"storage_bytes":stored,"delivery_bytes":len(lme.wire(received)),
                    "gold_span_in_delivery":qa.span_present(reference, received),
                    "retrieved_evidence_turn_recall":lme.recall(marked,{(r[0],r[1]) for r in received}),
                    "abstained":qa.normalize(prediction) in ("", "unknown"),
                    **qa.score(prediction, reference), **cost,"reader_seconds":seconds})
    return out


def gate(rows):
    oracle = [r for r in rows if r["policy"] == "oracle_marked_turns"]
    positive = [r for r in oracle if r["gold_span_in_delivery"]]
    hit = sum(r["exact_match"] for r in oracle)
    pos_hit = sum(r["exact_match"] for r in positive)
    # A calibration minimum, not evidence of semantic validity.
    return {"oracle_n":len(oracle),"oracle_exact":hit,"literal_positive_n":len(positive),
            "literal_positive_exact":pos_hit,
            "passed":bool(oracle and positive and 2*hit>=len(oracle) and 4*pos_hit>=3*len(positive))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("dataset", type=Path)
    p.add_argument("--encoder", type=Path, required=True)
    p.add_argument("--decoder", type=Path, required=True)
    p.add_argument("--tokenizer", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    args = p.parse_args()
    raw = args.dataset.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=lme.SOURCE_SHA256:
        p.error("dataset digest mismatch")
    data = json.loads(raw)
    if len(data)!=500 or len({r["question_id"] for r in data})!=500:
        p.error("expected 500 distinct cases")
    dev = sorted(data,key=lambda r:hashlib.sha256(r["question_id"].encode()).digest())[:80]
    eligible = [r for r in dev if not r["question_id"].endswith("_abs") and r["question_type"] in qa.TYPES]
    del data, raw, dev
    reader = FlanReader(args.encoder,args.decoder,args.tokenizer)
    rows, unscorable = [], []
    for i, r in enumerate(eligible):
        try:
            reference_text(r["answer"])
        except ValueError:
            unscorable.append({"question_id":r["question_id"],"question_type":r["question_type"],"reason":"unsupported reference"})
        else:
            rows.extend(evaluate(r,reader))
        print(f"{i+1}/{len(eligible)}",flush=True)
    payload = {"mode":"dev_generative_qa_gate","source_sha256":lme.SOURCE_SHA256,"selected_count":80,
        "reserved_count":420,"eligible_count":len(eligible),"scored_count":len(eligible)-len(unscorable),
        "unscorable":unscorable,"model_revision":REV,"encoder_sha256":ENCODER_SHA,"decoder_sha256":DECODER_SHA,
        "tokenizer_git_blob":TOKENIZER_BLOB,"runtime":reader.runtime,"delivery_budget":lme.DELIVERY,
        "max_input":MAX_INPUT,"max_output":MAX_OUTPUT,"retriever":"tfidf","gate":gate(rows),"rows":rows}
    args.output.write_bytes(lme.wire(payload))


if __name__=="__main__":
    main()
