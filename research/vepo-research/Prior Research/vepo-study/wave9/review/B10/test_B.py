import unittest

from B import frontier


class FrontierTests(unittest.TestCase):
    def test_empty_layers_and_constant_verdict(self):
        self.assertEqual(frontier(("P", ()), 0), ((0, 0, 0),))
        for verdict in ("U", "F"):
            with self.subTest(verdict=verdict):
                self.assertEqual(frontier((verdict, ()), 0), ())

    def test_merges_by_destination_then_prunes_at_end(self):
        layers = (
            (
                (0, 7, 1, "P", 0, 5),
                (0, 4, 0, "P", 0, 0),
            ),
            (
                (4, 9, 1, "P", 0, 5),
                (7, 9, 1, "P", 3, -4),
                (4, 2, 0, "P", 0, 0),
                (7, 9, 0, "P", 0, 0),
            ),
            (
                (9, 0, 1, "P", 2, 4),
                (2, 0, 0, "F", 0, 100),
                (2, 0, 1, "P", 1, 7),
                (9, 0, 0, "P", 0, 0),
            ),
        )
        graph = ("P", layers)
        self.assertEqual(frontier(graph, 10), ((0, 5, 1), (1, 7, 4), (2, 9, 5)))
        self.assertEqual(frontier(graph, 1), ((0, 5, 1), (1, 7, 4)))

    def test_no_eligible_path_in_budget(self):
        layers = (((0, 0, 0, "U", 0, 40), (0, 0, 1, "P", 4, -3)),)
        self.assertEqual(frontier(("P", layers), 3), ())
        self.assertEqual(frontier(("P", layers), 4), ((4, -3, 1),))

    def test_many_layers_with_huge_budget_and_small_frontier(self):
        amount = 10**100
        layer = ((0, 0, 0, "P", 0, 0), (0, 0, 1, "P", amount, amount))
        self.assertEqual(
            frontier(("P", (layer,) * 2000), amount),
            ((0, 0, 0), (amount, amount, 1)),
        )


if __name__ == "__main__":
    unittest.main()
