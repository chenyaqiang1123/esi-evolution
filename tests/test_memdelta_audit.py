import json
from pathlib import Path
import tempfile
import unittest

from experiments.continuity.memdelta_audit import (
    FULL, RAG, MODELS, joint_compare, load_verdicts, paired,
)


class MemDeltaAuditTests(unittest.TestCase):
    def test_exhaustive_paired_cells(self):
        a = dict(a=True, b=True, c=False, d=False)
        b = dict(a=True, b=False, c=True, d=False)
        self.assertEqual(paired(a, b), dict(n=4, full_correct=2, rag_correct=2,
                                           both_correct=1, full_only=1, rag_only=1, neither=1))
        with self.assertRaises(ValueError):
            paired(a, dict(z=True))

    def test_joint_requires_each_reader_correct(self):
        v = {}
        for m in MODELS:
            for s in (FULL, RAG):
                v[m, s, "a"] = True
                v[m, s, "b"] = True
        v[MODELS[0], FULL, "a"] = False
        v[MODELS[1], RAG, "b"] = False
        self.assertEqual(joint_compare(v, {"a", "b"}), dict(n=2, full_correct=1,
                         rag_correct=1, both_correct=0, full_only=1, rag_only=1, neither=0))

    def test_verdict_key_coverage_and_original_score(self):
        k = (MODELS[1], RAG, "id")
        source = {k: {"score": False, "question_type": "multi-session"}}
        v = dict(key="|".join(k), model=k[0], strategy=k[1], question_id=k[2],
                 question_type="multi-session", score_gpt4o_mini=False, score_haiku=True)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "v.jsonl"
            p.write_text(json.dumps(v) + "\n")
            self.assertEqual(load_verdicts(p, source, {k}), {k: True})
            p.write_text((json.dumps(v) + "\n") * 2)
            with self.assertRaises(ValueError):
                load_verdicts(p, source, {k})
            p.write_text(json.dumps(dict(v, score_gpt4o_mini=True)) + "\n")
            with self.assertRaises(ValueError):
                load_verdicts(p, source, {k})
            p.write_text("")
            with self.assertRaises(ValueError):
                load_verdicts(p, source, {k})


if __name__ == "__main__":
    unittest.main()
