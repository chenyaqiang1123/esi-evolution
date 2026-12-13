import copy
import json
from pathlib import Path
import unittest
from benchmark.acb_v02 import validate_record, STATUSES

FIXTURE = Path(__file__).resolve().parents[1] / "benchmark/example-v02.json"

class TestACBV02(unittest.TestCase):
    def setUp(self):
        self.x = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_unknown_and_missing(self):
        result = validate_record(self.x)
        self.assertTrue(result["schema_valid"])
        self.assertFalse(result["eligible_for_evidence_review"])
        self.assertEqual(result["field_status"]["K"], "unassessed")

    def test_all_h_statuses(self):
        for c in self.x["oversight"]:
            self.x["oversight"][c] = {"value": True, "evidence_refs": ["fixture"]}
        for status in STATUSES:
            with self.subTest(status=status):
                self.x["fields"]["H"] = {"status": status, "metric_ids": [],
                    "evidence_refs": [] if status == "unassessed" else ["fixture"]}
                self.assertEqual(validate_record(self.x)["eligible_for_evidence_review"],
                                 status == "supported_in_scope")
        self.x["fields"]["H"]["status"] = "supported_in_scope"
        self.x["oversight"]["audit"]["value"] = False
        self.assertFalse(validate_record(self.x)["eligible_for_evidence_review"])

    def test_invalid_records(self):
        changes = [
            lambda x: x.pop("task_id"),
            lambda x: x.update(extra=1),
            lambda x: x.update(evidence_class="certified"),
            lambda x: x["fields"]["K"].update(status="passed"),
            lambda x: x["fields"]["K"].update(metric_ids=["demo-loss"]),
            lambda x: x["fields"]["I"].update(metric_ids=["absent"]),
            lambda x: x["fields"]["I"].update(status="supported_in_scope", metric_ids=[]),
            lambda x: x["outcomes"][0].update(value=float("inf")),
            lambda x: x["outcomes"][0].update(value=True),
            lambda x: x["outcomes"].append(x["outcomes"][0]),
            lambda x: x["resources"][0].update(unit="J"),
            lambda x: x["resources"][0].update(kind="measured_energy", unit="J", uncertainty=.1, references=["fixture"]),
            lambda x: x["oversight"]["stop"].update(value=True),
            lambda x: x.update(commit="main"),
            lambda x: x.update(protocol_version="0.1"),
            lambda x: x["resources"][1].update(value=0),
        ]
        for i, change in enumerate(changes):
            with self.subTest(case=i):
                v = copy.deepcopy(self.x)
                change(v)
                with self.assertRaises(ValueError):
                    validate_record(v)
