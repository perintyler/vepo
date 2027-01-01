import unittest

from pareto import frontier


class FrontierTests(unittest.TestCase):
    def test_sparse_states_and_equal_points(self):
        graph = ("P", (
            ((0, 4, 1, "P", 1, 2), (0, 8, 0, "P", 0, 0)),
            ((4, 0, 1, "P", 3, 4), (8, 0, 1, "P", 1, 2),
             (4, 0, 0, "P", 0, 0), (8, 0, 0, "P", 0, 0)),
        ))
        self.assertEqual(frontier(graph, 4), ((0, 0, 0), (1, 2, 1), (4, 6, 3)))
        self.assertEqual(frontier(graph, 1), ((0, 0, 0), (1, 2, 1)))

    def test_verdicts_negative_values_and_dominance(self):
        self.assertEqual(frontier(("F", ()), 0), ())
        self.assertEqual(frontier(("P", ()), 0), ((0, 0, 0),))
        layer = ((0, 0, 0, "U", 0, 99), (0, 0, 1, "F", 0, 100))
        self.assertEqual(frontier(("P", (layer,)), 0), ())
        layer = ((0, 0, 0, "P", 0, -3), (0, 0, 1, "P", 1, -3))
        self.assertEqual(frontier(("P", (layer,)), 1), ((0, -3, 0),))

    def test_long_graph_with_huge_budget(self):
        huge = 10**100
        neutral = ((0, 0, 1, "P", 0, 0), (0, 0, 0, "P", 0, 0))
        paid = ((0, 0, 0, "P", 0, 0), (0, 0, 1, "P", huge, huge))
        graph = ("P", (neutral,) * 1999 + (paid,))
        self.assertEqual(frontier(graph, huge), ((0, 0, 0), (huge, huge, 1 << 1999)))
