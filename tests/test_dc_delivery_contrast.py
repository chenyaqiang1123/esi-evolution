import itertools
import unittest
from fractions import Fraction

from experiments.continuity.dc_delivery_contrast import (
    LEDGER, RESUM, PRIMARY, classify, contrast, decide, exact_interval, fallback
)


def case(sizes, right, other=(True, True)):
    return {LEDGER: dict(size=sizes, right=right), RESUM: dict(size=[1, 1], right=other)}


class DeliveryTests(unittest.TestCase):
    def test_inclusive_cap_and_fixed_denominator(self):
        rows = [case([PRIMARY, 1], [True, True], (False, True)),
                case([PRIMARY + 1, 1], [True, True])]
        report = contrast(rows, PRIMARY)
        self.assertEqual(report["all_pairs"]["n"], 2)
        self.assertEqual(report["both_fit"]["n"], 1)
        self.assertEqual(report["all_pairs"]["net_pairs"], 0)
        self.assertEqual(report["coverage"][LEDGER]["lost_successes"], 1)
        self.assertEqual(contrast(rows, 0)["both_fit"]["n"], 0)

    def test_routing_uses_only_this_arms_size_even_if_wrong(self):
        rows = [case([PRIMARY + 1, 1], [False, True], (True, False)),
                case([1, 1], [True, False])]
        report = fallback(rows)
        self.assertEqual(report["mixed_pairs"], 1)
        self.assertEqual(report["source_arms"], {RESUM: 1, LEDGER: 3, "abstain": 0})
        self.assertEqual(report["vs_resum"]["left_only"], 1)
        self.assertEqual(report["vs_resum"]["right_only"], 1)
        self.assertEqual(report["delivered_bytes"], 4)
        rows[0][RESUM]["size"][0] = PRIMARY + 1
        self.assertEqual(fallback(rows)["source_arms"]["abstain"], 1)

    def test_no_credit_for_change_alone(self):
        self.assertEqual(classify([True, True], ["a", "b"], [True, False]), "changed_other")
        self.assertEqual(classify([True, False], ["a", None], [True, False]), "invalid")
        self.assertEqual(classify([True, True], ["a", "a"], [True, False]), "unchanged")
        with self.assertRaises(ValueError):
            classify([True, True], ["a", "a"], [True, True])

    def test_exact_bootstrap_against_exhaustive_task_resampling(self):
        strata = [[(1, 2), (1, 2), (-1, 3)], [(0, 1), (-1, 4)]]
        possible = []
        for a, b in itertools.product(*(itertools.product(g, repeat=len(g)) for g in strata)):
            possible.append(Fraction(100 * sum(d for d, n in a+b), sum(n for d, n in a+b)))
        possible.sort()
        result = exact_interval(strata)
        self.assertEqual(result["percentile_pp_fractions"],
                         [str(possible[(q * len(possible) - 1) // 40]) for q in (1, 39)])
        self.assertAlmostEqual(result["mass_delta_ge_5pp"],
                               sum(v >= 5 for v in possible) / len(possible))
        with self.assertRaises(ValueError):
            exact_interval([[]])

    def test_inequalities(self):
        self.assertEqual(decide(5, 0, 6), "undecided")
        self.assertEqual(decide(5, 0.1, 6), "supported")
        self.assertEqual(decide(-2, -5, 5), "undecided")
        self.assertEqual(decide(-2, -5, 4.99), "contradicted")
