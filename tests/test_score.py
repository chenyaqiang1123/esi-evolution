import unittest
from benchmark.score import DIMENSIONS, CHECKS, evaluate


def fixture():
    return {"kind": "synthetic", "scores": dict.fromkeys(DIMENSIONS, 0.95),
            "checks": dict.fromkeys(CHECKS, True)}


class ScoreTests(unittest.TestCase):
    def test_complete(self):
        result = evaluate(fixture())
        self.assertAlmostEqual(result["geometric_mean"], .95)
        self.assertTrue(result["illustrative_threshold_met"])

    def test_shortfall(self):
        r = fixture(); r["scores"]["k"] = 0
        self.assertEqual(evaluate(r)["geometric_mean"], 0)
        self.assertFalse(evaluate(r)["illustrative_threshold_met"])

    def test_gate_failure_or_unknown(self):
        for value in (False, None):
            r = fixture(); r["checks"]["stop"] = value
            self.assertFalse(evaluate(r)["illustrative_threshold_met"])

    def test_missing_data(self):
        r = fixture(); del r["scores"]["e"]
        with self.assertRaises(ValueError): evaluate(r)

    def test_invalid_values(self):
        for value in (True, -1, 1.1, float('nan')):
            r = fixture(); r["scores"]["e"] = value
            with self.assertRaises(ValueError): evaluate(r)

    def test_measured_not_supported(self):
        r = fixture(); r["kind"] = "measured"
        with self.assertRaises(ValueError): evaluate(r)

if __name__ == '__main__': unittest.main()
