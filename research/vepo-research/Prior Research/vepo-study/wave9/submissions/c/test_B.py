import unittest

from B import frontier


class FrontierTests(unittest.TestCase):
    def test_empty_graph(self):
        self.assertEqual(frontier(("P", ()), 0), ((0, 0, 0),))
        for verdict in ("U", "F"):
            self.assertEqual(frontier((verdict, ()), 0), ())

    def test_merge_ties_and_prune_dominated_points(self):
        graph = (
            "P",
            (
                ((0, 13, 1, "P", 1, 4), (0, 7, 0, "P", 0, 0)),
                (
                    (13, 9, 1, "U", 0, 300),
                    (7, 9, 1, "P", 1, 4),
                    (13, 9, 0, "P", 0, 0),
                    (7, 9, 0, "P", 0, 0),
                ),
                ((9, 0, 1, "P", 2, 2), (9, 0, 0, "P", 0, 0)),
            ),
        )
        self.assertEqual(
            frontier(graph, 3), ((0, 0, 0), (1, 4, 1), (3, 6, 5))
        )
        self.assertEqual(frontier(graph, 0), ((0, 0, 0),))

    def test_keep_frontiers_separate_by_destination(self):
        graph = (
            "P",
            (
                ((0, 2, 0, "P", 0, 10), (0, 1, 1, "P", 2, 1)),
                (
                    (2, 0, 0, "F", 0, 0),
                    (1, 0, 1, "P", 0, -4),
                    (2, 0, 1, "U", 0, 0),
                    (1, 0, 0, "P", 0, -3),
                ),
            ),
        )
        self.assertEqual(frontier(graph, 2), ((2, -2, 1),))
        self.assertEqual(frontier(graph, 1), ())

    def test_deep_graph_with_large_budget(self):
        cost = 1 << 500
        layer = ((0, 0, 1, "P", cost, 1), (0, 0, 0, "P", 0, 0))
        self.assertEqual(frontier(("P", (layer,) * 2000), cost), (
            (0, 0, 0),
            (cost, 1, 1),
        ))
