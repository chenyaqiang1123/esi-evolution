import unittest
import tempfile
from pathlib import Path
from experiments.continuity.dc_reader_gate import (MODELS, REVISION, QWEN_TEMPLATE, OutputJournal,
    delivery_summary, dev_group, digest, incomplete_summary, read_report, score, verify_report,
    without_state, write_new_json)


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
        rows[0].update(status="RuntimeError", correct_a=False, prompt_tokens=None, completion_tokens=None)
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
                           prompt_sha256=digest(entry["prompt"]), action_sha256=digest(action), elapsed_seconds=1.0, finish_reason="stop")
        report = dict(source_revision=REVISION, model="qwen", model_source=MODELS["qwen"],
                      rows=rows, summary=score(rows),
                      runtime=dict(context=4096, seed=20261221, temperature=0, max_tokens=32,
                                   n_batch=512, gpu_layers=0, threads=4, n_threads_batch=4,
                                   chat_template_sha256=QWEN_TEMPLATE, effective_chat_format="chat_template.default",
                                   llama_cpp_python="0.3.38", python="3.12.16", machine="x86_64"))
        self.assertEqual(verify_report(report, selected)["oracle_pairs_correct"], 4)
        partial = incomplete_summary(rows[:15], selected)
        self.assertEqual(partial["oracle_pairs_completed"], 5)
        self.assertEqual(partial["oracle_pairs_correct_so_far"], 4)
        self.assertEqual(partial["oracle_pairs_max_possible"], 15)
        with self.assertRaises(ValueError):
            incomplete_summary(rows[1:15], selected)
        report["runtime"]["chat_template_sha256"] = digest("wrong")
        with self.assertRaises(ValueError):
            verify_report(report, selected)
        report["runtime"]["chat_template_sha256"] = QWEN_TEMPLATE
        # A missing observation cannot reduce the checkpoint upper bound.
        placeholder = dict(rows[0], status="not_run", correct_a=False, action_sha256=None,
                           prompt_tokens=None, completion_tokens=None)
        with self.assertRaises(ValueError):
            incomplete_summary([placeholder], selected)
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


    def test_output_journal_never_replaces_existing_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            initial = {"status": "in_progress", "rows": []}
            j = OutputJournal(out, initial)
            self.assertEqual(read_report(j.partial), initial)
            self.assertFalse(out.exists())
            with self.assertRaises(FileExistsError):
                OutputJournal(out, initial)
            next_data = {"status": "in_progress", "rows": [1]}
            j.checkpoint(next_data)
            self.assertEqual(read_report(j.partial), next_data)
            j.finish({"completed": True})
            with self.assertRaises(FileExistsError):
                j.finish({"completed": False})
            self.assertEqual(read_report(out), {"completed": True})
            self.assertEqual(read_report(j.partial), next_data)
            with self.assertRaises(FileExistsError):
                write_new_json(out, {})
            # Different suffixes do not address the same journal.
            other = OutputJournal(out.with_suffix(".txt"), initial)
            self.assertNotEqual(j.partial, other.partial)

    def test_existing_legacy_partial_and_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "report.json"
            legacy = out.with_suffix(".partial.json")
            legacy.write_text("old")
            with self.assertRaises(FileExistsError):
                OutputJournal(out, {})
            self.assertEqual(legacy.read_text(), "old")
            legacy.unlink()
            out.symlink_to(Path(tmp) / "missing")
            with self.assertRaises(FileExistsError):
                OutputJournal(out, {})
            self.assertTrue(out.is_symlink())

    def test_strict_report_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "data.json"
            for raw in ('{"status":"not_run","status":"ok"}', '{"x":NaN}', '{"x":Infinity}'):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    read_report(path)


if __name__ == "__main__":
    unittest.main()
