import importlib.util
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("tae", Path(__file__).resolve().parents[1] / "experiments/continuity/tae_company_evidence.py")
tae = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tae)


def row(model, task, solved="1", steps="4", eir="0.5", task_type="routine"):
    return dict(model=model, task=task, solved=solved, steps=steps,
                effective_rate=eir, task_type=task_type, domain="d", subdomain="s")


class CompanyEvidenceTest(unittest.TestCase):
    def test_roster(self):
        self.assertEqual(tae.provider("Gemini3.1 Pro"), "Google")
        self.assertEqual(tae.provider("Kimi-K3"), "Moonshot")
        self.assertEqual(tae.provider("DeepSeek-X"), "DeepSeek")
        self.assertEqual(tae.provider("MiniMax-X"), "MiniMax")
        self.assertIsNone(tae.provider("other"))

    def test_matrix_validation(self):
        rows = [row("A","x"),row("A","y"),row("B","x"),row("B","y")]
        for bad in (rows[:-1], rows + [rows[0]], rows[:-1]+[row("B","y",task_type="strategic")],
                    rows[:-1]+[row("B","y",eir="NaN")], rows[:-1]+[row("B","y",steps="-1")]):
            with self.assertRaises(ValueError):
                tae.normalize(bad)

    def test_pair_conditions_and_missing_eir(self):
        per, meta = tae.normalize([
            row("A","x",steps="6"),row("A","y",steps="3",eir=""),
            row("A","z",solved="0",steps="9"),row("B","x",steps="2",eir="0.8"),
            row("B","y",steps="1"),row("B","z",steps="5")])
        p = tae.pair_result(per,"A","B",sorted(meta))
        self.assertEqual((p["both_solved"],p["a_only_solved"],p["b_only_solved"],p["neither_solved"]),(2,0,1,0))
        self.assertEqual(p["step_a_minus_b_on_common_success"]["mean"],3)
        self.assertEqual(p["eir_a_minus_b_on_common_success"]["n"],1)
        self.assertAlmostEqual(p["eir_a_minus_b_on_common_success"]["mean"],-.3)
        s = tae.one_summary(per["A"],sorted(meta))
        self.assertEqual(s["eir_success_n"],1)
        self.assertEqual(s["calls_per_success_including_failed_runs"],9)

    def test_frontier(self):
        m = [dict(model="A",accuracy=.8,r=2),dict(model="B",accuracy=.7,r=3),
             dict(model="C",accuracy=.9,r=4),dict(model="D",accuracy=.8,r=2)]
        self.assertEqual(tae.pareto(m,"r"),["A","C","D"])

    def test_input_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"input.csv"
            p.write_text("x\n1\n")
            with self.assertRaises(ValueError):
                tae.read_pinned(p, "0"*64)

    def test_empty_pair(self):
        per, meta = tae.normalize([row("A","x",solved="0"),row("B","x",solved="1")])
        p = tae.pair_result(per,"A","B",sorted(meta))
        self.assertIsNone(p["step_a_minus_b_on_common_success"]["mean"])


if __name__ == "__main__":
    unittest.main()
