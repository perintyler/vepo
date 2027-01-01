from fractions import Fraction
from functools import cache
import random
import unittest

from witness import choose


def exhaustive(edges, costs, chances, findings):
    """Evaluate the entire adaptive decision tree for a small instance."""
    vertices = {vertex for edge in edges for vertex in edge}
    edges = tuple(frozenset(edge) for edge in edges)
    positive = frozenset(v for v in vertices if findings.get(v) == "hit")
    negative = frozenset(
        v for v in vertices if findings.get(v) in {"miss", "unknown"}
    )

    @cache
    def evaluate(positive, negative):
        candidates = {
            v
            for edge in edges
            if edge.isdisjoint(positive)
            for v in edge - negative
        }
        if not candidates:
            return Fraction(), None
        alternatives = []
        for vertex in candidates:
            on_hit, _ = evaluate(positive | {vertex}, negative)
            on_miss, _ = evaluate(positive, negative | {vertex})
            probability = chances[vertex]
            expected = costs[vertex] + probability * on_hit + (1 - probability) * on_miss
            alternatives.append((expected, vertex))
        return min(alternatives)

    expected, action = evaluate(positive, negative)
    return action, expected


class HeldTests(unittest.TestCase):
    def assert_choice(self, expected, edges, costs, chances, findings):
        before = edges[:], costs.copy(), chances.copy(), findings.copy()
        actual = choose(edges, costs, chances, findings)
        self.assertIsInstance(actual, tuple)
        self.assertIsInstance(actual[1], Fraction)
        self.assertEqual(actual, expected)
        self.assertEqual((edges, costs, chances, findings), before)

    def test_seeded_small_instances(self):
        rng = random.Random(972066)
        for case in range(90):
            vertices = tuple("abcdefg"[:rng.randrange(1, 8)])
            edges = [
                tuple(rng.sample(vertices, rng.randrange(1, len(vertices) + 1)))
                for _ in range(rng.randrange(8))
            ]
            if edges and case % 3 == 0:
                edges.append(rng.choice(edges))
            costs = {v: rng.randrange(1, 9) for v in (*vertices, "unused")}
            chances = {
                v: Fraction(rng.randrange(1, 11), 11) for v in costs
            }
            findings = {"unused": "hit"}
            for vertex in vertices:
                outcome = rng.choice((None, None, None, "hit", "miss", "unknown"))
                if outcome:
                    findings[vertex] = outcome
            with self.subTest(case=case, edges=edges, findings=findings):
                expected = exhaustive(edges, costs, chances, findings)
                self.assert_choice(expected, edges, costs, chances, findings)

    def test_overlapping_higher_order_edges(self):
        edges = [
            ("a", "b", "c", "d", "e"),
            ("b", "d", "f", "g"),
            ("d", "h", "i", "j"),
            ("a", "f", "j"),
            ("c", "d"),
            ("b", "f"),
            ("b", "d", "f", "g"),
        ]
        costs = dict(zip("abcdefghij", (6, 1, 4, 3, 2, 5, 2, 3, 3, 3)))
        chances = {
            name: Fraction(n, 13) for n, name in enumerate("abcdefghij", 1)
        }
        findings = {"i": "unknown", "j": "miss"}
        self.assert_choice(
            exhaustive(edges, costs, chances, findings), edges, costs, chances, findings
        )

    def test_exact_rational_tie_and_near_tie(self):
        edges = [("b", "a")]
        costs = {"a": 2, "b": 3}
        chances = {"a": Fraction(2, 7), "b": Fraction(3, 7)}
        self.assert_choice(("a", Fraction(29, 7)), edges, costs, chances, {})
        offset = Fraction(1, 10**40)
        chances["b"] += offset
        self.assert_choice(
            ("b", Fraction(29, 7) - 2 * offset), edges, costs, chances, {}
        )

    def test_non_greedy_first_action(self):
        edges = [("a", "b"), ("a", "c")]
        costs = {"a": 7, "b": 2, "c": 2}
        chances = {"a": Fraction(4, 5), "b": Fraction(1, 2), "c": Fraction(1, 2)}
        # Each leaf has a higher immediate expected edge coverage per cost.
        self.assert_choice(("a", Fraction(39, 5)), edges, costs, chances, {})

    def test_strict_subset_and_superset_each_matter(self):
        edges = [("a", "b"), ("d", "c", "b", "a")]
        costs = dict.fromkeys("abcd", 1)
        chances = dict.fromkeys("abcd", Fraction(1, 2))
        self.assert_choice(
            ("b", Fraction(7, 4)), edges, costs, chances, {"a": "miss"}
        )
        self.assert_choice(
            ("b", Fraction(1)), edges, costs, chances, {"a": "unknown", "c": "hit"}
        )
        self.assert_choice(
            ("c", Fraction(3, 2)),
            edges,
            costs,
            chances,
            {"a": "miss", "b": "unknown"},
        )

    def test_terminal_including_unrelated_findings(self):
        edges = [("a", "b"), ("b", "c"), ("d",)]
        costs = dict.fromkeys("abcd", 1)
        chances = dict.fromkeys("abcd", Fraction(1, 3))
        findings = {"a": "miss", "b": "hit", "d": "unknown", "extra": "hit"}
        self.assert_choice((None, Fraction()), edges, costs, chances, findings)
        self.assert_choice((None, Fraction()), [], costs, chances, findings)

    def test_thousand_components_after_shared_vertex_is_eliminated(self):
        edges = []
        costs = {"shared": 1}
        chances = {"shared": Fraction(1, 2)}
        for index in reversed(range(1000)):
            first, second = f"a{index:04}", f"b{index:04}"
            edges.append(("shared", first, second))
            costs[first] = costs[second] = 1
            chances[first] = Fraction(1, 4)
            chances[second] = Fraction(3, 4)
        for outcome in ("miss", "unknown"):
            with self.subTest(outcome=outcome):
                self.assert_choice(
                    ("b0000", Fraction(1250)),
                    edges,
                    costs,
                    chances,
                    {"shared": outcome},
                )


if __name__ == "__main__":
    unittest.main()
