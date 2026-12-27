import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from experiments.continuity.continuity_recalibration import main, paired_bootstrap, sha256


ROOT = Path(__file__).resolve().parents[1]


class RecalibrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = main(ROOT)

    def test_bootstrap_is_deterministic_and_paired(self):
        self.assertEqual(paired_bootstrap([1, -1, 2]), paired_bootstrap([1, -1, 2]))
        self.assertAlmostEqual(paired_bootstrap([1, -1, 2])["estimate"], 2/3)

    def test_archives_and_overlap(self):
        checks = self.result["longmemeval_s"]["archive_checks"]
        self.assertEqual(checks["calibration_rows"], 1672)
        self.assertEqual(checks["density_archive_rows"], 2128)
        self.assertEqual(checks["overlap_non_timing_differences"], 0)
        for item in self.result["inputs"]:
            self.assertEqual(len(item["decoded_zip_sha256"]), 64)

    def test_only_calibration_ids_and_no_reserved_ids(self):
        lme = self.result["longmemeval_s"]
        self.assertEqual(lme["non_abstention_ids"], 76)
        self.assertEqual(len(lme["question_ids"]), 76)
        self.assertEqual(lme["reserved_ids_opened"], 0)

    def test_pairing_and_limits(self):
        self.assertEqual(len(self.result["longmemeval_s"]["comparisons"]), 18)
        for cell in self.result["longmemeval_s"]["comparisons"]:
            self.assertTrue(cell["all_pairs_within_both_limits"])
            self.assertTrue(all(x["n_pairs"] == 76 for x in cell["metrics"].values()))

    def test_dc_cluster_limit_is_explicit(self):
        dc = self.result["dc_bench"]
        self.assertEqual(len(dc["method_results"]), 23)
        self.assertFalse(dc["task_group_clustered_intervals"]["available"])

    def test_script_reproduces_archived_evidence_byte_for_byte(self):
        archived = ROOT / "archive/evidence/continuity-recalibration-2026-12-27.json"
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "continuity-recalibration.json"
            subprocess.run(
                [sys.executable, str(ROOT / "experiments/continuity/continuity_recalibration.py"),
                 "--output", str(output)],
                cwd=ROOT,
                check=True,
            )
            self.assertEqual(output.read_bytes(), archived.read_bytes())


if __name__ == "__main__":
    unittest.main()
