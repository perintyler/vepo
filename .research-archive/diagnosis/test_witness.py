from fractions import Fraction
import unittest

from witness import choose


class ChooseTests(unittest.TestCase):
    def test_empty_and_finished_edges(self):
        self.assertEqual(choose([], {}, {}, {}), (None, Fraction(0)))
        self.assertEqual(
            choose(
                [("a", "b"), ("c", "d")],
                dict.fromkeys("abcd", 1),
                dict.fromkeys("abcd", Fraction(1, 2)),
                {"a": "hit", "c": "miss", "d": "unknown", "z": "hit"},
            ),
            (None, Fraction(0)),
        )

    def test_hit_covers_an_edge_but_shared_vertex_can_still_be_needed(self):
        edges = [("a", "b"), ("b", "c"), ("d", "e")]
        costs = dict.fromkeys("abcde", 1)
        chances = dict.fromkeys("abcde", Fraction(1, 2))
        findings = {"a": "hit", "c": "unknown", "d": "miss", "z": "hit"}
        self.assertEqual(choose(edges, costs, chances, findings), ("b", Fraction(2)))
        self.assertEqual(edges, [("a", "b"), ("b", "c"), ("d", "e")])
        self.assertEqual(findings, {"a": "hit", "c": "unknown", "d": "miss", "z": "hit"})
        self.assertEqual(costs, dict.fromkeys("abcde", 1))
        self.assertEqual(chances, dict.fromkeys("abcde", Fraction(1, 2)))

    def test_miss_can_split_a_connected_component(self):
        self.assertEqual(
            choose(
                [("a", "b"), ("b", "c")],
                dict.fromkeys("abc", 1),
                dict.fromkeys("abc", Fraction(1, 2)),
                {},
            ),
            ("b", Fraction(2)),
        )

    def test_each_of_two_nested_edges_changes_the_result(self):
        costs = {"a": 3, "b": 1}
        chances = {"a": Fraction(1, 2), "b": Fraction(3, 4)}
        self.assertEqual(
            choose([("a",), ("a", "b"), ("b", "a")], costs, chances, {}),
            ("a", Fraction(7, 2)),
        )
        self.assertEqual(
            choose([("a", "b")], costs, chances, {}),
            ("b", Fraction(7, 4)),
        )
        self.assertEqual(choose([("a",)], costs, chances, {}), ("a", Fraction(3)))

    def test_exact_tie_between_different_costs_and_chances(self):
        self.assertEqual(
            choose(
                [("z", "a")],
                {"a": 2, "z": 1},
                {"a": Fraction(2, 3), "z": Fraction(1, 3)},
                {},
            ),
            ("a", Fraction(7, 3)),
        )

    def test_global_tie_uses_the_best_available_action_in_each_component(self):
        self.assertEqual(
            choose(
                [("a", "z"), ("b", "c")],
                {"a": 5, "z": 1, "b": 1, "c": 1},
                dict.fromkeys("azbc", Fraction(1, 2)),
                {},
            ),
            ("b", Fraction(5)),
        )

    def test_many_independent_components(self):
        edges = [(f"p{i:04d}", f"q{i:04d}") for i in reversed(range(1000))]
        vertices = [vertex for edge in edges for vertex in edge]
        self.assertEqual(
            choose(
                edges,
                dict.fromkeys(vertices, 1),
                dict.fromkeys(vertices, Fraction(1, 2)),
                {},
            ),
            ("p0000", Fraction(1500)),
        )


if __name__ == "__main__":
    unittest.main()
