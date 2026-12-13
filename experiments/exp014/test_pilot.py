"""Synthetic-only checks; no UCI data and no empirical results."""
import unittest
import numpy as np
from pilot import (parse_batch, feature_sets, sample_training, evaluate_pair,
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
        self.assertEqual(m, 36)
        self.assertEqual([len(samples[g][1]) for g in GROUPS], [72, 72, 72, 36, 72])
        self.assertTrue(np.array_equal(samples["inherited"][0], samples["randomized-history"][0]))
        self.assertTrue(np.array_equal(samples["recent-only"][0][:m], samples["inherited"][0][:m]))
        changed = {i: (x.copy(), y.copy()) for i, (x, y) in data.items()}
        for i in range(6, 11):
            changed[i][0][:] = 999
            changed[i][1][:] = 6
        _, future, hashes2 = sample_training(changed, 6, SEEDS[0])
        self.assertEqual(hashes, hashes2)
        for g in GROUPS:
            self.assertTrue(np.array_equal(samples[g][0], future[g][0]))
            self.assertTrue(np.array_equal(samples[g][1], future[g][1]))
        self.assertTrue(np.array_equal(np.sort(samples["inherited"][1][m:]),
                                       np.sort(samples["randomized-history"][1][m:])))

    def test_fresh_fit_and_central_control(self):
        r = evaluate_pair(fixture(), 6, SEEDS[0], feature_sets()["steady32"])
        self.assertEqual(r["failures"], [])
        self.assertTrue(r["centralized_prediction_equal"])
        self.assertIsNotNone(r["delta_k"])
        for v in r["conditions"].values():
            self.assertEqual(v["n"], 72)
            self.assertEqual(sum(map(sum, v["confusion"])), 72)
        self.assertEqual(r["conditions"]["inherited"]["correct"],
                         r["conditions"]["centralized-same-access"]["correct"])

    def test_failure_excludes_pair(self):
        data = fixture()
        data[5][1][:] = 1
        r = evaluate_pair(data, 6, SEEDS[0], feature_sets()["steady32"])
        self.assertIsNone(r["delta_k"])
        self.assertTrue(r["failures"])

    def test_unseen_class_and_summary(self):
        a = metrics(np.array([1, 6]), np.array([1, 1]))
        self.assertEqual(a["accuracy"], 0.5)
        self.assertEqual(a["per_class_recall"]["6"], 0.0)
        self.assertIsNone(a["per_class_recall"]["2"])
        rows = [{"target":t, "delta_k":.1, "delta_intact_vs_randomized":.2} for t in TARGETS]
        rows.append({"target":6, "delta_k":None})
        result = summarize(rows)
        self.assertAlmostEqual(result["equal_batch_mean_delta_k"], .1)
        self.assertEqual(result["batches"][0]["failed_pairs"], 1)
        np.testing.assert_allclose(result["batches"][0]["failure_sensitivity_bounds"], [-.45,.55])
        self.assertIsNone(summarize(rows[:1])["equal_batch_mean_delta_k"])


if __name__ == "__main__":
    unittest.main()
