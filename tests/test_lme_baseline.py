import unittest

from experiments.continuity import lme_baseline as lme


class TestContinuityBaseline(unittest.TestCase):
    def record(self):
        return {
            "question_id": "q1", "question_type": "knowledge-update",
            "question": "which color", "answer": "red secret",
            "haystack_session_ids": ["answer_123", "unrelated_id"],
            "haystack_dates": ["2024-01-01", "2024-01-02"],
            "haystack_sessions": [[{"role":"user","content":"the color is blue","has_answer": True}],
                                  [{"role":"user","content":"the color is red"}]],
            "answer_session_ids": ["answer_123"],
        }

    def test_separate_ids_and_labels(self):
        rows, sessions, turns = lme.separate(self.record())
        self.assertEqual(sessions, {0})
        self.assertEqual(turns, {(0, 0)})
        for excluded in (b"answer_123", b"unrelated_id", b"has_answer", b"red secret", b"which color"):
            self.assertNotIn(excluded, lme.wire(rows))
        self.assertEqual(lme.decode(lme.encode(rows)), rows)

    def test_relabel_and_query_do_not_change_payload(self):
        record = self.record()
        rows, _, _ = lme.separate(record)
        record["question"], record["answer"] = "changed", "changed"
        record["answer_session_ids"] = ["unrelated_id"]
        record["haystack_sessions"][0][0]["has_answer"] = False
        self.assertEqual(rows, lme.separate(record)[0])

    def test_caps_and_whole_turns(self):
        rows = [[0, i, "d", "user", "text " + str(i) * 20] for i in range(20)]
        for policy in (lme.coverage_order, lme.salience_order, lambda r: reversed(range(len(r)))):
            for budget in (16, 40, 128, 1024):
                packed = lme.pack(rows, policy(rows), budget)
                self.assertLessEqual(len(packed), budget)
                self.assertTrue(all(r in rows for r in lme.decode(packed)))
        self.assertLessEqual(len(lme.wire(lme.deliver(rows, 60))), 60)

    def test_both_readers_and_reset(self):
        results = lme.evaluate(self.record(), budgets=(128,))
        self.assertEqual(len(results), 10)
        for row in results:
            self.assertLessEqual(row["delivery_bytes"], lme.DELIVERY)
            if row["budget"] is not None:
                self.assertLessEqual(row["bytes"], row["budget"])
            if row["policy"] == "reset":
                self.assertEqual(row["retrieved_evidence_turn_recall"], 0)

    def test_mismatched_labels_fail(self):
        record = self.record()
        record["answer_session_ids"] = ["missing"]
        with self.assertRaises(ValueError):
            lme.separate(record)


if __name__ == "__main__":
    unittest.main()
