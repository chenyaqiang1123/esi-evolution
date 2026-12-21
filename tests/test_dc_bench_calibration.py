from pathlib import Path
import hashlib
import tempfile
import unittest
from experiments.continuity import dc_bench_calibration as c

def pair():
    return dict(pair_id="p", type="fact", recall_distance_a=6, task_id="t",
                decision_differs=False, answers_a=["left"], answers_b=["right"],
                action_set=["left","right"])

def probes():
    return [dict(pair_id="p",arm="A",correct=["blue"]),
            dict(pair_id="p",arm="B",correct=["green"])]

def row(arm,expected,prediction,correct,error=None,tokens=20):
    return dict(pair_id="p",arm=arm,correct_set=expected,predicted=prediction,
                correct=correct,error=error,prompt_tokens=tokens)


class DCBenchAuditTests(unittest.TestCase):
    def test_pair_disjoint_and_references_complete(self):
        p=pair()
        c.gold([p],probes())
        p["answers_b"]=["left"]
        with self.assertRaises(ValueError): c.gold([p],probes())
        with self.assertRaises(ValueError): c.gold([pair()],probes()[:1])

    def test_independent_score_and_failed_call(self):
        _,labels=c.gold([pair()],probes())
        a=row("A",["left"],"left",True)
        b=row("B",["right"],"right",False,error="timeout",tokens=None)
        got=c.score([b,a],labels["arms"])
        self.assertEqual(got["p","B"],(False,True,None))
        with self.assertRaises(ValueError): c.score([a,a],labels["arms"])
        with self.assertRaises(ValueError): c.score([a],labels["arms"])
        b["correct"]=True
        with self.assertRaises(ValueError): c.score([a,b],labels["arms"])
        b["correct"]=False; b["correct_set"]=["left"]
        with self.assertRaises(ValueError): c.score([a,b],labels["arms"])

    def test_paired_not_arm_accuracy(self):
        m,l=c.gold([pair()],probes())
        l1=c.score([row("A",["blue"],"blue",True),row("B",["green"],"green",True)],l["probes"])
        l2=c.score([row("A",["left"],"left",True),row("B",["right"],"left",False)],l["arms"])
        result=c.summarize([c.pair_row("d","p",m["p"],l1,l2)])
        self.assertEqual(result["l1_only_correct"],1)
        self.assertEqual(result["l2_both_correct"],0)
        self.assertEqual(result["l2_one_correct"],1)
        self.assertEqual(result["l1_token_sum"],40)
        self.assertEqual(result["l1_token_n"],2)

    def test_digest_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"input.jsonl"
            p.write_bytes(b"x")
            e={"bytes":1,"sha256":hashlib.sha256(b"x").hexdigest()}
            self.assertEqual(c.verified(p,e),b"x")
            p.write_bytes(b"y")
            with self.assertRaises(ValueError): c.verified(p,e)

    def test_complete_roster(self):
        self.assertEqual(len(c.paths()),8*(2+23*2))
        self.assertEqual(len(c.paths()),len(set(c.paths())))
        self.assertEqual(c.result_path("railplan","full","arms"),"railplan/results/railplan_release_arms_reason.jsonl")


if __name__=="__main__": unittest.main()
