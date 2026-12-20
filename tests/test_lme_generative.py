import unittest
from experiments.continuity import lme_generative as gen


class FakeReader:
    def __init__(self):
        self.calls=[]
    def read(self, question, rows):
        self.calls.append((question,gen.prompt(question,rows)))
        return ("12" if rows else "unknown"),rows,{"input_tokens":1,"generated_tokens":1,
            "decoder_token_slots":1,"output_cap_reached":False,"dropped_turns":0}


class TestGenerative(unittest.TestCase):
    def case(self):
        return {"question_id":"q","question_type":"knowledge-update","question":"What is the number?",
                "answer":12,"haystack_session_ids":["hidden"],"haystack_dates":["2025-01-01"],
                "haystack_sessions":[[{"role":"user","content":"The number is 12.","has_answer":True}]],
                "answer_session_ids":["hidden"]}
    def test_reference(self):
        self.assertEqual(gen.reference_text(-12),"-12")
        for x in (True,1.2,[],None,"  "):
            with self.assertRaises(ValueError):
                gen.reference_text(x)
    def test_whole_turn_and_question(self):
        rows=[[0,0,"d","user","a"],[0,1,"d","user","x"*gen.MAX_INPUT]]
        kept,ids=gen.select_rows("unique question",rows,lambda s:list(s))
        self.assertEqual(kept,rows[:1]);self.assertLessEqual(len(ids),gen.MAX_INPUT)
        self.assertIn("unique question","".join(ids))
    def test_no_leak_and_reset(self):
        r=self.case();reader=FakeReader();result=gen.evaluate(r,reader)
        self.assertEqual([x["policy"] for x in result],list(gen.POLICIES))
        self.assertEqual([x["exact_match"] for x in result],[0,1,1])
        self.assertTrue(result[0]["abstained"]);self.assertEqual(len(reader.calls),3)
        self.assertTrue(all("hidden" not in p and "has_answer" not in p for _,p in reader.calls))
        self.assertTrue(all("prediction" not in row and "answer" not in row for row in result))
        other=self.case();other["answer"]=999;other["haystack_sessions"][0][0]["has_answer"]=False
        reader2=FakeReader();gen.evaluate(other,reader2)
        self.assertEqual(reader.calls[:2],reader2.calls[:2])
        self.assertNotEqual(reader.calls[-1],reader2.calls[-1])
    def test_gate(self):
        rows=[{"policy":"oracle_marked_turns","exact_match":v,"gold_span_in_delivery":i<4}
              for i,v in enumerate([1,1,1,0,1,0,0,0])]
        self.assertTrue(gen.gate(rows)["passed"])
        rows[2]["exact_match"]=0
        self.assertFalse(gen.gate(rows)["passed"])
        self.assertFalse(gen.gate([])["passed"])


if __name__=="__main__":
    unittest.main()
