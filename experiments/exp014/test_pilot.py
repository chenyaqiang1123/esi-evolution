"""Synthetic-only checks; no UCI data and no empirical results."""
import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile
import numpy as np
from pilot import (verify_runtime, load_reviewed_data, parse_batch, feature_sets, sample_training, evaluate_pair,
                   summarize, metrics, GROUPS, TARGETS, SEEDS)


def fixture():
    rng = np.random.default_rng(42)
    out = {}
    for t in range(1, 11):
        y = np.tile(np.arange(1, 7), 12)
        x = rng.normal(0, 0.3, (len(y), 128)) + y[:, None] + t*0.01
        out[t] = (x, y)
    return out


class TestPilot(unittest.TestCase):
    def test_parser(self):
        line = "1 " + " ".join(f"{i}:0.5" for i in range(1, 129))
        x, y = parse_batch(line.encode())
        self.assertEqual(x.shape, (1, 128))
        self.assertEqual(y.tolist(), [1])
        with self.assertRaises(ValueError):
            parse_batch(line.replace("128:0.5", "127:0.5").encode())
        with self.assertRaises(ValueError):
            parse_batch(line.replace("128:0.5", "128:nan").encode())

    def test_runtime_and_manifest(self):
        from pilot import PINS
        with patch("pilot.version_info", return_value={"python":"3.12.11","packages":PINS}):
            self.assertEqual(verify_runtime()["python"], "3.12.11")
        with patch("pilot.version_info", return_value={"python":"3.13.5","packages":PINS}):
            with self.assertRaises(ValueError):
                verify_runtime()
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                load_reviewed_data(Path(d), {}, exploratory=True)

    def test_features(self):
        f = feature_sets()
        self.assertEqual(len(f["full128"]), 128)
        for name in ("steady32", "rising32", "random32"):
            self.assertEqual(len(set(f[name])), 32)
        self.assertEqual(f["steady32"][:4].tolist(), [0, 1, 8, 9])
        self.assertEqual(f["rising32"][:4].tolist(), [2, 3, 10, 11])
        self.assertTrue(np.array_equal(f["random32"], feature_sets()["random32"]))

    def test_sampling_ignores_future_and_labels(self):
        data = fixture()
        m, samples, hashes = sample_training(data, 6, SEEDS[0])
        self.assertEqual(m, 18)
        self.assertEqual([len(samples[g][1]) for g in GROUPS], [36, 36, 36, 18])
        self.assertTrue(np.array_equal(samples["historical-mix"][0], samples["randomized-history"][0]))
        self.assertTrue(np.array_equal(samples["recent-only"][0][:m], samples["historical-mix"][0][:m]))
        changed = {i: (x.copy(), y.copy()) for i, (x, y) in data.items()}
        for i in range(6, 11):
            changed[i][0][:] = 999
            changed[i][1][:] = 6
        _, future, hashes2 = sample_training(changed, 6, SEEDS[0])
        self.assertEqual(hashes, hashes2)
        for g in GROUPS:
            self.assertTrue(np.array_equal(samples[g][0], future[g][0]))
            self.assertTrue(np.array_equal(samples[g][1], future[g][1]))
        self.assertTrue(np.array_equal(np.sort(samples["historical-mix"][1][m:]),
                                       np.sort(samples["randomized-history"][1][m:])))

    def test_fresh_fit_high_collinearity(self):
        data = fixture()
        for x, _ in data.values():
            x[:, 1:] = x[:, :1]
        r = evaluate_pair(data, 6, SEEDS[0], feature_sets()["full128"])
        self.assertEqual(r["failures"], [])
        self.assertIsNotNone(r["history_effect"])
        for v in r["conditions"].values():
            self.assertEqual(v["n"], 72)
            self.assertEqual(sum(map(sum, v["confusion"])), 72)
        self.assertTrue(all(isinstance(v["resources"]["converged"], bool) for v in r["conditions"].values()))

    def test_failure_excludes_pair(self):
        data = fixture()
        data[5][1][:] = 1
        r = evaluate_pair(data, 6, SEEDS[0], feature_sets()["steady32"])
        self.assertIsNone(r["history_effect"])
        self.assertTrue(r["failures"])

    def test_convergence_summary(self):
        def row(target, effect, converged):
            return {"target": target, "history_effect": effect,
                    "delta_intact_vs_randomized": 0.0,
                    "conditions": {g: {"resources": {"converged": converged if g == "historical-mix" else True}}
                                   for g in GROUPS}}
        rows = [row(t, .1, True) for t in TARGETS] + [row(6, -.3, False)]
        result = summarize(rows)
        b = result["batches"][0]
        self.assertEqual(b["fully_converged_pairs"], 1)
        self.assertEqual(b["nonconverged_successful_pairs"], 1)
        self.assertEqual(b["nonconverged_fits_by_condition"]["historical-mix"], 1)
        self.assertAlmostEqual(b["mean_history_effect"], -.1)
        self.assertAlmostEqual(b["converged_only_mean_history_effect"], .1)
        self.assertAlmostEqual(result["equal_batch_converged_only_mean_history_effect"], .1)
        self.assertEqual(summarize([{"target":6,"history_effect":.1,"delta_intact_vs_randomized":.1}])["batches"][0]["convergence_unknown_successful_pairs"],1)

    def test_unseen_class_and_summary(self):
        a = metrics(np.array([1, 6]), np.array([1, 1]))
        self.assertEqual(a["accuracy"], 0.5)
        self.assertEqual(a["per_class_recall"]["6"], 0.0)
        self.assertIsNone(a["per_class_recall"]["2"])
        rows = [{"target":t, "history_effect":.1, "delta_intact_vs_randomized":.2} for t in TARGETS]
        rows.append({"target":6, "history_effect":None})
        result = summarize(rows)
        self.assertAlmostEqual(result["equal_batch_mean_history_effect"], .1)
        self.assertEqual(result["batches"][0]["failed_pairs"], 1)
        np.testing.assert_allclose(result["batches"][0]["failure_sensitivity_bounds"], [-.45,.55])
        self.assertIsNone(summarize(rows[:1])["equal_batch_mean_history_effect"])


if __name__ == "__main__":
    unittest.main()
