import unittest
from experiments.continuity.dc_reader_gate import REVISION, digest
from experiments.continuity.dc_reader_stage import (FIXED, LIMIT_SECONDS, MODEL, PROTOCOL, TARGET,
                                                     inspect, ordered, verify)


class StageTests(unittest.TestCase):
    def setUp(self):
        self.selected = []
        for i in range(16):
            pair = dict(pair_id=str(i), task_id=str(i), type="fact", answers_a=["go"], answers_b=["back"])
            entries = [dict(arm=a, prompt=str(i) * (i + 1) + a, action_set=["go", "back"]) for a in "ABZ"]
            self.selected.append(("domain", pair, *entries))

    def add(self, rows, correct=True):
        _, nxt = inspect(rows, self.selected)
        domain, pair, entry = nxt
        action = ("go" if entry["arm"] == "A" else "back") if correct else (
            "back" if entry["arm"] == "A" else "go")
        row = dict(domain=domain, pair=digest(domain + ":" + pair["pair_id"]),
                   task_group=digest(domain + ":" + pair["task_id"]), change=pair["type"],
                   arm=entry["arm"], status="ok", prompt_sha256=digest(entry["prompt"]),
                   action_sha256=digest(action), correct_a=action == "go", correct_b=action == "back",
                   prompt_tokens=100, completion_tokens=1, elapsed_seconds=1.0,
                   launch_offset_seconds=2.0 * len(rows))
        rows.append(row)
        return row

    def test_short_circuit_and_exact_failure_bound(self):
        rows = []
        for _ in range(13):
            self.assertEqual(self.add(rows, False)["arm"], "A")
        result, nxt = inspect(rows, self.selected)
        self.assertEqual((result["oracle_pairs_lower"], result["oracle_pairs_upper"]), (0, 3))
        self.assertEqual(result["outcome"], "threshold_impossible")
        self.assertIsNone(nxt)
        with self.assertRaises(ValueError):
            inspect(rows + [rows[-1]], self.selected)

    def test_success_requires_both_arms_and_does_not_impute(self):
        rows = []
        for _ in range(4):
            self.assertEqual(self.add(rows)["arm"], "A")
            self.assertEqual(self.add(rows)["arm"], "B")
        result, nxt = inspect(rows, self.selected)
        self.assertEqual((result["oracle_pairs_lower"], result["oracle_pairs_upper"]), (4, 16))
        self.assertEqual(result["outcome"], "threshold_met")
        self.assertIsNone(nxt)

    def test_wrong_b_disqualifies_pair_and_a_only_is_undecided(self):
        rows = []
        self.add(rows)
        result, _ = inspect(rows, self.selected)
        self.assertEqual((result["oracle_pairs_lower"], result["oracle_pairs_upper"]), (0, 16))
        self.add(rows, False)
        result, _ = inspect(rows, self.selected)
        self.assertEqual((result["oracle_pairs_lower"], result["oracle_pairs_upper"]), (0, 15))
        with self.assertRaises(ValueError):
            inspect(rows[::-1], self.selected)

    def test_tampering_rejected(self):
        rows = []
        self.add(rows)
        rows[0]["correct_a"] = False
        with self.assertRaises(ValueError):
            inspect(rows, self.selected)

    def test_budgeted_report_verification(self):
        rows = []
        self.add(rows)
        summary, _ = inspect(rows, self.selected)
        report = dict(protocol=PROTOCOL, source_revision=REVISION, model_source=MODEL,
                      runtime=FIXED, limit_seconds=LIMIT_SECONDS, target=TARGET, rows=rows,
                      summary=summary, inference_wall_seconds=LIMIT_SECONDS + 1,
                      stop_reason="time_limit")
        self.assertEqual(verify(report, self.selected), summary)
        report["inference_wall_seconds"] = 3
        with self.assertRaises(ValueError):
            verify(report, self.selected)
        report["inference_wall_seconds"] = 400
        report["rows"][0]["launch_offset_seconds"] = 360
        with self.assertRaises(ValueError):
            verify(report, self.selected)

    def test_order_is_independent_of_original_order(self):
        self.assertEqual(ordered(self.selected), ordered(self.selected[::-1]))
        with self.assertRaises(ValueError):
            ordered(self.selected[:-1])


if __name__ == "__main__":
    unittest.main()
