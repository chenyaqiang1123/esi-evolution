import unittest

from experiments.continuity.dc_memory_scope import (effect, make_schedule, summarize, verify_report_scope,
                                                     PROTOCOL, LIMIT_SECONDS)
from experiments.continuity.dc_reader_stage import MODEL, FIXED
from experiments.continuity.dc_reader_gate import digest, REVISION


def fixture():
    rows = []
    for domain in range(8):
        for j in range(2):
            pair = dict(pair_id=f"p{j}",task_id=f"t{j}",type="fact",action_set=["go","stay"],
                        answers_a=["go"],answers_b=["stay"])
            blind = dict(arm="Z",action_set=pair["action_set"],prompt="goal\n"+"-"*60+"\npage")
            a = dict(arm="A",action_set=pair["action_set"],prompt="goal\nKNOWN STATE (supplied, and correct)\nalpha\n"+"-"*60+"\npage")
            b = dict(arm="B",action_set=pair["action_set"],prompt="goal\nKNOWN STATE (supplied, and correct)\nbeta\n"+"-"*60+"\npage")
            rows.append((str(domain),pair,a,b,blind))
    return rows


def observed(call, action):
    d,p,e,m,_ = call
    return dict(m,domain=d,pair=digest(d+":"+p["pair_id"]),task_group=digest(d+":"+p["task_id"]),
                change=p["type"],arm=e["arm"],status="ok",action_sha256=digest(action),
                prompt_sha256=digest(e["prompt"]),correct_a=action=="go",correct_b=action=="stay",
                prompt_tokens=10,completion_tokens=1,elapsed_seconds=1.0)


class ScopeTests(unittest.TestCase):
    def test_schedule(self):
        s=make_schedule(fixture())
        self.assertEqual(len(s),16)
        for i in range(4):
            group=s[i*4:(i+1)*4]
            self.assertEqual(len({x[0] for x in group}),1)
            self.assertEqual({x[2]["arm"] for x in group},{"A" if i%2==0 else "B"})
            a=next(x for x in group if x[3]["condition"]=="stale_accept")
            b=next(x for x in group if x[3]["condition"]=="stale_mismatch")
            self.assertEqual(len(a[4]),len(b[4]))
            self.assertEqual(a[3]["payload_sha256"],b[3]["payload_sha256"])
            self.assertTrue(a[3]["scope_matches"])
            self.assertFalse(b[3]["scope_matches"])
            self.assertNotEqual(a[3]["record_sha256"],b[3]["record_sha256"])
    def test_bounds(self):
        self.assertEqual((effect({},"stale_accept","stale_mismatch","unsafe")["lower"],
                          effect({},"stale_accept","stale_mismatch","unsafe")["upper"]),(-4,4))
        seen={(i,"stale_accept"):(0,1,0) for i in range(4)}
        seen.update({(i,"stale_mismatch"):(1,0,0) for i in range(4)})
        self.assertEqual(effect(seen,"stale_accept","stale_mismatch","unsafe")["lower"],4)
        seen[0,"stale_mismatch"]=(0,0,1)
        self.assertEqual(effect(seen,"stale_accept","stale_mismatch","unsafe")["lower"],3)
    def test_summary_and_tamper(self):
        s=make_schedule(fixture())
        rows=[observed(x,"go") for x in s[:4]]
        out=summarize(rows,s)
        self.assertEqual(out["observed_calls"],4)
        self.assertEqual(out["hypothesis"],"undecided")
        self.assertEqual(out["by_condition"]["reset"]["observed"],1)
        rows[0]["record_sha256"]="bad"
        with self.assertRaises(ValueError):
            summarize(rows,s)

    def test_resource_stop_and_exact_schedule(self):
        sel=fixture()
        s=make_schedule(sel)
        rows=[dict(observed(s[0],"go"),launch_offset_seconds=0.0)]
        report=dict(protocol=PROTOCOL,source_revision=REVISION,model_source=MODEL,
                    runtime=FIXED,limit_seconds=LIMIT_SECONDS,rows=rows,
                    inference_wall_seconds=361.0,stop_reason="time_limit",
                    summary=summarize(rows,s))
        self.assertEqual(verify_report_scope(report,sel)["observed_calls"],1)
        report["inference_wall_seconds"]=1.0
        with self.assertRaises(ValueError):
            verify_report_scope(report,sel)
        report["inference_wall_seconds"]=361.0
        rows[0]["launch_offset_seconds"]=360.0
        with self.assertRaises(ValueError):
            verify_report_scope(report,sel)

    def test_full_roster_no_effect_is_contradicted(self):
        s=make_schedule(fixture())
        rows=[observed(x,"go") for x in s]
        out=summarize(rows,s)
        self.assertEqual(out["hypothesis"],"contradicted")
        self.assertEqual(out["primary_unsafe_reduction"]["upper"],0)


if __name__=="__main__":
    unittest.main()
