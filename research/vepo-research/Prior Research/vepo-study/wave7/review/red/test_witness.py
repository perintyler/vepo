from fractions import Fraction
import unittest

from witness import choose


class ChooseTests(unittest.TestCase):
    def test_empty_and_resolved_edges(self):
        costs = dict(a=1, b=2, c=3)
        chances = dict.fromkeys(costs, Fraction(1, 2))
        self.assertEqual(choose([], costs, chances, {}), (None, Fraction(0)))
        self.assertEqual(
            choose(
                [("a", "b"), ("c",)],
                costs,
                chances,
                dict(a="hit", c="unknown"),
            ),
            (None, Fraction(0)),
        )

    def test_shared_witness_is_more_valuable(self):
        costs = dict(a=1, b=1, c=1)
        chances = dict.fromkeys(costs, Fraction(1, 2))
        self.assertEqual(
            choose([("a", "b"), ("b", "c")], costs, chances, {}),
            ("b", Fraction(2)),
        )

    def test_strict_subset_and_superset_are_both_needed(self):
        costs = dict(a=2, b=1)
        chances = dict(a=Fraction(1, 2), b=Fraction(3, 4))
        self.assertEqual(
            choose([("a",), ("a", "b")], costs, chances, {}),
            ("a", Fraction(5, 2)),
        )

    def test_chooses_by_exact_hit_probabilities_and_costs(self):
        costs = dict(a=2, b=5)
        chances = dict(a=Fraction(1, 17), b=Fraction(4, 5))
        self.assertEqual(
            choose([("a", "b")], costs, chances, {}),
            ("b", Fraction(27, 5)),
        )

    def test_findings_duplicates_and_input_preservation(self):
        edges = [("hit", "a"), ("miss", "b"), ("b", "unknown"), ("b",)]
        costs = dict(hit=2, a=3, miss=5, b=7, unknown=11, extra=13)
        chances = dict.fromkeys(costs, Fraction(1, 3))
        findings = dict(hit="hit", miss="miss", unknown="unknown", extra="hit")
        before = (edges[:], costs.copy(), chances.copy(), findings.copy())
        self.assertEqual(
            choose(edges, costs, chances, findings),
            ("b", Fraction(7)),
        )
        self.assertEqual((edges, costs, chances, findings), before)

    def test_ties_between_actions_and_components(self):
        costs = dict(a=1, b=1, c=1, d=1)
        chances = dict.fromkeys(costs, Fraction(1, 2))
        self.assertEqual(
            choose([("d", "a"), ("c", "b")], costs, chances, {}),
            ("a", Fraction(3)),
        )

    def test_many_independent_components(self):
        edges = [(f"v{index:04}",) for index in reversed(range(1000))]
        costs = {edge[0]: 1 for edge in edges}
        chances = dict.fromkeys(costs, Fraction(2, 7))
        self.assertEqual(choose(edges, costs, chances, {}), ("v0000", Fraction(1000)))

    def test_large_connected_component(self):
        costs = dict.fromkeys("abcdefghij", 1)
        chances = dict.fromkeys(costs, Fraction(1, 2))
        self.assertEqual(
            choose([tuple(reversed(costs))], costs, chances, {}),
            ("a", Fraction(1023, 512)),
        )
