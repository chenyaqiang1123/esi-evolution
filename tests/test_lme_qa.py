import unittest
from experiments.continuity import lme_qa as qa


class FakeReader:
    def __init__(self):
        self.calls=[]
    def read(self, question, rows):
        self.calls.append((question, qa.render(rows)))
        return ("blue" if rows else ""), {"windows":int(bool(rows)),
                 "input_tokens":0, "padded_token_slots":0, "window_cap_reached":False}


class TestQA(unittest.TestCase):
    def row(self):
        return {"question_id":"q","question_type":"single-session-user",
                "question":"What is the color?","answer":"blue",
                "haystack_session_ids":["secret_id"],"haystack_dates":["2025-01-01"],
                "haystack_sessions":[[{"role":"user","content":"the color is blue","has_answer":True}]],
                "answer_session_ids":["secret_id"]}
    def test_strict_metric(self):
        self.assertEqual(qa.score("  BLUE\n","blue")["exact_match"],1)
        self.assertEqual(qa.score("1.2","12")["exact_match"],0)
        self.assertEqual(qa.score("-2","2")["exact_match"],0)
        self.assertEqual(qa.score("","blue")["lexical_f1"],0)
        self.assertEqual(qa.score("blue green","blue")["lexical_f1"],2/3)
    def test_literal_span_boundaries(self):
        self.assertFalse(qa.span_present("2",[[0,0,"d","u","2025"]]))
        self.assertTrue(qa.span_present("BLUE",[[0,0,"d","u","a blue ball"]]))
    def test_paired_arms_and_no_labels_to_reader(self):
        reader=FakeReader(); rows=qa.evaluate(self.row(),reader)
        self.assertEqual(len(rows),7)
        self.assertEqual(len(reader.calls),7)
        for question,context in reader.calls:
            self.assertEqual(question,"What is the color?")
            self.assertNotIn("has_answer",context); self.assertNotIn("secret_id",context)
        for r in rows:
            self.assertLessEqual(r["delivery_bytes"],8192)
            self.assertNotIn("prediction",r); self.assertNotIn("answer",r)
            if r["budget"] is not None:self.assertLessEqual(r["storage_bytes"],r["budget"])
        self.assertEqual(rows[0]["exact_match"],0)
        self.assertEqual(rows[-1]["policy"],"oracle_marked_turns")
    def test_changed_reference_keeps_normal_decoding_inputs(self):
        a=self.row(); r1=FakeReader(); qa.evaluate(a,r1)
        a["answer"]="green"; a["haystack_sessions"][0][0]["has_answer"]=False
        r2=FakeReader(); qa.evaluate(a,r2)
        self.assertEqual(r1.calls[:-1],r2.calls[:-1])
        self.assertNotEqual(r1.calls[-1],r2.calls[-1])


if __name__=="__main__":
    unittest.main()
