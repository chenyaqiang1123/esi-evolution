import hashlib
from copy import deepcopy
import tempfile
import unittest
from pathlib import Path

from experiments.continuity.dc_cost_lifecycle import (
    CAP, DIVIDER, EAGER, FIXED, LAZY, LEDGER, MARKER, RECENCY, SUMMARY,
    break_even, decision, io_policy, io_replay, payload, replay, roster_index,
    verify_bytes, verify_io_observation, quality
)


def arm(ledger=CAP+1, summary=7, lr=True, sr=True):
    results={m:dict(data=b"x"*3,right=False,error=False,invalid=False,
                    prompt_bytes=100,prompt_tokens=9) for m in FIXED}
    results[LEDGER].update(data=b"L"*ledger,right=lr,prompt_tokens=20)
    results[SUMMARY].update(data=b"S"*summary,right=sr,prompt_tokens=8)
    return results


class CostTests(unittest.TestCase):
    def test_exact_recency_insertion_and_rule_identity(self):
        goal="GOAL\ngo\n\n";rules="SITE RULES\nrule\n\n"
        suffix=DIVIDER+"CURRENT PAGE\nobs\nANSWER:"
        blind=goal+rules+suffix
        notation="NOTATION\nsyntax\n\n"; history="HISTORY\nreal history\n\n"
        prompt=goal+notation+rules+history+suffix
        entry={"prompt":prompt,"prompt_sha256":hashlib.sha256(prompt.encode()).hexdigest()}
        self.assertEqual(payload(entry,blind,RECENCY[0]),(notation+history).encode())
        for bad in (prompt.replace("rule","other"),prompt.replace("obs","other"),prompt.replace("go","stop")):
            with self.assertRaises(ValueError):payload({"prompt":bad},blind,RECENCY[0])

    def test_memory_block(self):
        b="GOAL\nX\n\n"+DIVIDER+"CURRENT X"
        p="GOAL\nX\n\n"+MARKER+"hi\n\n"+DIVIDER+"CURRENT X"
        self.assertEqual(payload({"state":"hi","prompt":p},b,LEDGER),b"hi")
        with self.assertRaises(ValueError):payload({"state":"hi","prompt":p+"bad"},b,LEDGER)

    def test_provenance_and_roster(self):
        data=b"x"
        good=hashlib.sha1(b"blob 1\0x").hexdigest()
        self.assertEqual(verify_bytes(data,{"bytes":1,"git_blob_sha1":good}),data)
        with self.assertRaises(ValueError):verify_bytes(b"y",{"bytes":1,"git_blob_sha1":good})
        row={"pair_id":"p","arm":"A","arm_id":"pA"}
        self.assertEqual(roster_index([row],{("p","A")}),{("p","A"):row})
        with self.assertRaises(ValueError):roster_index([row,row],{("p","A")})

    def test_lazy_charges_rejected_before_fallback(self):
        x=arm()
        request,keep,selected=decision(x,LAZY)
        self.assertEqual(set(request),{LEDGER,SUMMARY})
        self.assertEqual(sum(map(len,request.values())),CAP+8)
        self.assertEqual(selected,SUMMARY)
        self.assertEqual(keep,{SUMMARY:b"S"*7})
        x=arm(ledger=CAP,lr=False)
        req,keep,selected=decision(x,LAZY)
        self.assertEqual(set(req),{LEDGER})
        self.assertEqual(selected,LEDGER) # correctness never routes
        self.assertEqual(len(keep[LEDGER]),CAP)
        req,keep,selected=decision(x,EAGER)
        self.assertEqual(len(req),2)
        self.assertEqual(keep,{})
        self.assertIsNone(selected)
        x=arm(ledger=3,summary=4)
        self.assertEqual(len(decision(x,EAGER)[1]),2)

    def test_unknown_tokens_and_pair_denominator(self):
        a=arm()
        b=arm(ledger=3)
        a[SUMMARY]["prompt_tokens"]=None
        rows=[dict(key="p1",arms={"A":a,"B":b})]
        metrics,_=replay(rows)
        m=metrics[LAZY]
        self.assertEqual(m["successful_pairs"],1)
        self.assertEqual(m["reader_attempts"],2)
        self.assertEqual(m["known_prompt_token_arms"],1)
        self.assertEqual(m["unknown_prompt_token_arms"],1)
        self.assertEqual(m["known_reader_input_tokens"],20)
        self.assertEqual(m["delivered_payload_bytes"],10)
        self.assertEqual(metrics[LEDGER]["successful_pairs"],0)
        self.assertIsNone(break_even(metrics)[LEDGER])
        self.assertEqual(break_even(metrics)[SUMMARY]["exact_rhs"],-12)

    def test_local_io_counts_and_abstention(self):
        rows=[dict(key="p1",arms={"A":arm(),"B":arm(ledger=CAP+1,summary=CAP+1)})]
        with tempfile.TemporaryDirectory() as d:
            m=io_policy(rows,LAZY,Path(d))
            self.assertEqual(m["counts"]["lookup_queries"],2)
            self.assertEqual(m["counts"]["hits"],1)
            self.assertEqual(m["counts"]["insert_rows"],1)
            self.assertEqual(m["counts"]["written_payload_bytes"],7)
            self.assertEqual(m["counts"]["read_payload_bytes"],7)
            self.assertEqual(m["counts"]["deleted_rows"],1)
            self.assertEqual(list(Path(d).iterdir()),[])

    def test_max_fixed_comparator_on_group_draws(self):
        from experiments.continuity import dc_bench_calibration as src
        rows=[dict(domain=d,task="t") for d in src.DOMAINS]
        outcomes={m:[False]*8 for m in FIXED}
        outcomes[SUMMARY]=[True]*4+[False]*4
        outcomes[LAZY]=[True]*5+[False]*3
        r=quality(rows,outcomes)
        self.assertEqual(r["strongest_fixed"],SUMMARY)
        self.assertEqual(r["observed_delta_pp"],12.5)
        self.assertEqual(r["bootstrap_max_fixed_interval_pp"],[12.5,12.5])
        self.assertEqual(r["quality_hypothesis"],"supported")

    def test_io_archive_validation_not_retiming(self):
        rows=[dict(key="p1",arms={"A":arm(ledger=1),"B":arm(ledger=1)})]
        metrics,_=replay(rows)
        with tempfile.TemporaryDirectory() as d:
            observed=io_replay(rows,metrics,Path(d))
        self.assertTrue(verify_io_observation(observed,metrics))
        tamper=deepcopy(observed);tamper["runs"][LAZY][0]["counts"]["lookup_queries"]+=1
        with self.assertRaises(ValueError):verify_io_observation(tamper,metrics)
        tamper=deepcopy(observed);tamper["medians"][LAZY]["elapsed_ns"]["lookup_read_ns"]+=1
        with self.assertRaises(ValueError):verify_io_observation(tamper,metrics)


if __name__=="__main__":
    unittest.main()
