import unittest
from copy import deepcopy
from experiments.continuity.dc_reader_gate import REVISION, digest
from experiments.continuity.dc_reader_stage import (FIXED, LIMIT_SECONDS, MODEL, PROTOCOL, TARGET,
                                                     inspect, ordered, verify, TIMING_FORMAT, QWEN3_TEMPLATE)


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
                   arm=entry["arm"], status="ok", finish_reason="stop", prompt_sha256=digest(entry["prompt"]),
                   action_sha256=digest(action), correct_a=action == "go", correct_b=action == "back",
                   prompt_tokens=100, completion_tokens=1, elapsed_seconds=1.0,
                   launch_offset_seconds=2.0 * len(rows), return_offset_seconds=2.0 * len(rows) + 1.5)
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

    def report(self, rows, elapsed=LIMIT_SECONDS + 1, reason="time_limit"):
        summary, _ = inspect(rows, self.selected)
        return dict(protocol=PROTOCOL, source_revision=REVISION, model_source=MODEL,
                    runtime=dict(FIXED, n_threads_batch=8, python="3.12.16", machine="x86_64",
                                 effective_chat_format="chat_template.default", chat_template_sha256=QWEN3_TEMPLATE),
                    timing_format=TIMING_FORMAT, limit_seconds=LIMIT_SECONDS, target=TARGET, rows=rows,
                    summary=summary, inference_wall_seconds=elapsed, stop_reason=reason)

    def test_budgeted_report_verification(self):
        rows = []
        self.add(rows)
        report = self.report(rows)
        self.assertEqual(verify(report, self.selected), report["summary"])
        for elapsed in (3, float("nan"), float("inf"), -1, True):
            with self.subTest(elapsed=elapsed):
                bad = dict(report, inference_wall_seconds=elapsed)
                with self.assertRaises(ValueError):
                    verify(bad, self.selected)
        rows[0]["launch_offset_seconds"] = 360
        with self.assertRaises(ValueError):
            verify(report, self.selected)

    def test_original_thirteen_not_run_attack(self):
        # Generate the exact old attack without relying on the now-rejected
        # schedule: all 13 A arms in fixed order, with no actual observations.
        rows = []
        for domain, pair, a, _, _ in ordered(self.selected)[:13]:
            rows.append(dict(domain=domain, pair=digest(domain + ":" + pair["pair_id"]),
                task_group=digest(domain + ":" + pair["task_id"]), change=pair["type"],
                arm="A", status="not_run", prompt_sha256=digest(a["prompt"]), action_sha256=None,
                correct_a=False, correct_b=False, prompt_tokens=None, completion_tokens=None,
                elapsed_seconds=1.0, launch_offset_seconds=2.0*len(rows)))
        original_upper = inspect([], self.selected)[0]["oracle_pairs_upper"]
        self.assertEqual(original_upper, 16)
        with self.assertRaisesRegex(ValueError, "unknown or unexecuted"):
            inspect(rows, self.selected)
        fake_report = self.report([])
        fake_report.update(rows=rows, stop_reason="threshold_impossible", inference_wall_seconds=26)
        fake_report["summary"].update(oracle_pairs_upper=3, irrecoverable_pairs=13,
                                      observed_calls=13, outcome="threshold_impossible")
        with self.assertRaisesRegex(ValueError, "unknown or unexecuted"):
            verify(fake_report, self.selected)

    def test_status_and_usage_are_observation_contract(self):
        rows = []
        row = self.add(rows, False)
        for bad in ("", "not_run", "skipped", "timeout", "cancelled", "error", None, 0, True):
            with self.subTest(status=bad), self.assertRaises(ValueError):
                inspect([dict(row, status=bad, correct_a=False, correct_b=False)], self.selected)
        for status in ("RuntimeError", "ValueError"):
            failed = dict(row, status=status, action_sha256=None,
                          correct_a=False, correct_b=False, prompt_tokens=None, completion_tokens=None, finish_reason=None)
            summary, _ = inspect([failed], self.selected)
            self.assertEqual((summary["oracle_pairs_upper"], summary["calls_with_token_counts"]), (15, 0))
            with self.assertRaises(ValueError):
                inspect([dict(failed, prompt_tokens=100)], self.selected)
        invalid = dict(row, status="invalid_output", correct_a=False, correct_b=False, finish_reason="length")
        with self.assertRaises(ValueError):
            inspect([dict(invalid, finish_reason="stop")], self.selected)
        with self.assertRaises(ValueError):
            inspect([dict(row, finish_reason="length")], self.selected)
        self.assertEqual(inspect([invalid], self.selected)[0]["oracle_pairs_upper"], 15)
        with self.assertRaises(ValueError):
            inspect([dict(invalid, action_sha256="not-a-sha")], self.selected)
        for key, value in (("prompt_tokens", 0), ("prompt_tokens", True),
                           ("completion_tokens", 33), ("completion_tokens", 0),
                           ("completion_tokens", None), ("prompt_tokens", 4096),
                           ("elapsed_seconds", float("inf"))):
            with self.subTest(field=key, value=value), self.assertRaises(ValueError):
                inspect([dict(row, **{key: value})], self.selected)

    def test_timing_and_runtime_mutations(self):
        rows = []
        self.add(rows)
        self.add(rows)
        report = self.report(rows)
        for key, value in (("chat_template_sha256", digest("other")),
                           ("effective_chat_format", "other"), ("n_threads_batch", 4),
                           ("temperature", False), ("context", 4096.0)):
            bad = deepcopy(report); bad["runtime"][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                verify(bad, self.selected)
        for key, value in (("launch_offset_seconds", 1.0), ("return_offset_seconds", 1.0),
                           ("return_offset_seconds", 400.0), ("return_offset_seconds", 2.1)):
            bad = deepcopy(report); bad["rows"][1][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                verify(bad, self.selected)
        bad = deepcopy(report); del bad["rows"][0]["finish_reason"]
        with self.assertRaisesRegex(ValueError, "finish reason"):
            verify(bad, self.selected)
        with self.assertRaisesRegex(ValueError, "partial"):
            verify(dict(report, status="in_progress"), self.selected)
        bad = deepcopy(report); del bad["timing_format"]
        with self.assertRaisesRegex(ValueError, "legacy"):
            verify(bad, self.selected)
        # Unknown post-start gap alone is not a measured model failure.
        self.assertEqual(verify(self.report([]), self.selected)["oracle_pairs_upper"], 16)

    def test_original_between_call_budget_permits_final_overshoot(self):
        rows = []
        self.add(rows)
        rows[0].update(launch_offset_seconds=359.5, return_offset_seconds=361.0)
        report = self.report(rows, elapsed=361.01)
        self.assertEqual(verify(report, self.selected)["outcome"], "undecided")
        # The original rule forbids beginning the next arm after the clock cap.
        self.add(rows)
        rows[1].update(launch_offset_seconds=361.01, return_offset_seconds=362.2)
        with self.assertRaises(ValueError):
            verify(self.report(rows, elapsed=362.3), self.selected)

    def test_order_is_independent_of_original_order(self):
        self.assertEqual(ordered(self.selected), ordered(self.selected[::-1]))
        with self.assertRaises(ValueError):
            ordered(self.selected[:-1])


if __name__ == "__main__":
    unittest.main()
