import unittest
from experiments.continuity.dc_reader_gate import MODELS, REVISION, delivery_summary, dev_group, digest, incomplete_summary, score, verify_report, without_state


class ReaderGateTests(unittest.TestCase):
    def test_state_only_removal(self):
        blind = "goal\n\n" + "-" * 60 + "\npage"
        oracle = "goal\n\nKNOWN STATE (supplied, and correct)\nstate\n\n" + "-" * 60 + "\npage"
        self.assertEqual(without_state(oracle), blind)
        with self.assertRaises(ValueError):
            without_state(blind)

    def test_group_split_is_stable_and_domain_qualified(self):
        for d in ("a", "b"):
            for task in ("t00", "t01"):
                self.assertEqual(dev_group(d, task), int(digest(f"esi-dc-split-v1:{d}:{task}"), 16) % 5 == 0)

    def rows(self):
        rows = []
        for i in range(16):
            for arm in "ABZ":
                rows.append(dict(pair=str(i), arm=arm, status="ok",
                                 correct_a=arm == "A" or arm == "Z",
                                 correct_b=arm == "B" and i < 4,
                                 prompt_tokens=100, completion_tokens=1))
        return rows

    def test_delivery_cap_applies_to_both_arms(self):
        result = delivery_summary([(4096, 4096), (1, 4097), (16385, 2)])
        self.assertEqual(result["pairs_fitting"], {"4096": 1, "16384": 2, "65536": 3})
        self.assertEqual(result["arms"], 6)

    def test_gate_pair_not_arm_success(self):
        result = score(self.rows())
        self.assertEqual(result["oracle_pairs_correct"], 4)
        self.assertEqual(result["oracle_arms_correct"], 20)
        self.assertEqual(result["blind_pairs_correct"], 0)
        self.assertEqual(result["blind_arms_correct"], 16)
        self.assertTrue(result["eligible"])
        self.assertEqual(result["prompt_tokens"], 4800)

    def test_failure_retained(self):
        rows = self.rows()
        rows[0].update(status="invalid_output", correct_a=False, prompt_tokens=None, completion_tokens=None)
        result = score(rows)
        self.assertEqual(result["failed_or_invalid_calls"], 1)
        self.assertEqual(result["calls"], 48)
        self.assertEqual(result["calls_with_token_counts"], 47)
        self.assertFalse(result["eligible"])

    def test_archived_score_independently_matches_action_digest(self):
        selected = []
        rows = self.rows()
        for i in range(16):
            pair = dict(pair_id=str(i), task_id=str(i), type="fact", answers_a=["go"], answers_b=["back"])
            inputs = [dict(arm=a, prompt="prompt " + a, action_set=["go", "back"]) for a in "ABZ"]
            selected.append(("domain", pair, *inputs))
            for j, entry in enumerate(inputs):
                row = rows[3 * i + j]
                action = "back" if row["correct_b"] else "go"
                if entry["arm"] == "B" and not row["correct_b"]:
                    # The fixture's A gold is not the correct B answer, but
                    # the report must still truthfully record the A match.
                    row["correct_a"] = True
                row.update(domain="domain", pair=digest("domain:" + str(i)),
                           task_group=digest("domain:" + str(i)), change="fact",
                           prompt_sha256=digest(entry["prompt"]), action_sha256=digest(action))
        report = dict(source_revision=REVISION, model="qwen", model_source=MODELS["qwen"],
                      rows=rows, summary=score(rows),
                      runtime=dict(context=4096, seed=20261221, temperature=0, max_tokens=32,
                                   n_batch=512, gpu_layers=0, threads=4))
        self.assertEqual(verify_report(report, selected)["oracle_pairs_correct"], 4)
        partial = incomplete_summary(rows[:15], selected)
        self.assertEqual(partial["oracle_pairs_completed"], 5)
        self.assertEqual(partial["oracle_pairs_correct_so_far"], 4)
        self.assertEqual(partial["oracle_pairs_max_possible"], 15)
        with self.assertRaises(ValueError):
            incomplete_summary(rows[1:15], selected)
        report["rows"][0]["action_sha256"] = digest("back")
        with self.assertRaises(ValueError):
            verify_report(report, selected)

    def test_reject_incomplete_or_impossible_score(self):
        with self.assertRaises(ValueError):
            score(self.rows()[:-1])
        rows = self.rows()
        rows[0]["correct_b"] = True
        with self.assertRaises(ValueError):
            score(rows)


if __name__ == "__main__":
    unittest.main()
