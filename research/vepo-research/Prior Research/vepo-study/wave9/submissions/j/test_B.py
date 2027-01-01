import unittest

from B import frontier


class FrontierTests(unittest.TestCase):
    def test_budget_dominance_and_mask_tie(self):
        graph = ('P', (
            ((0, 0, 0, 'P', 0, 0),),
            ((0, 0, 0, 'P', 2, 5), (0, 0, 1, 'P', 1, 3)),
        ))
        self.assertEqual(frontier(graph, 2), ((1, 3, 2), (2, 5, 1)))

    def test_failing_paths_and_empty_graph(self):
        self.assertEqual(frontier(('U', ()), ()) , ())
        graph = ('P', (((0, 0, 0, 'F', 0, 100),),))
        self.assertEqual(frontier(graph, 0), ())

    def test_intermediate_pruning(self):
        graph = ('P', (
            ((0, 0, 0, 'P', 2, 1), (0, 0, 1, 'P', 1, 2)),
            ((0, 0, 0, 'P', 0, 1),),
        ))
        self.assertEqual(frontier(graph, 3), ((1, 3, 2),))


if __name__ == '__main__':
    unittest.main()
