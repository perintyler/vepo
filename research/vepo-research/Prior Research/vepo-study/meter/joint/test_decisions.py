import unittest

from decisions import evaluate
from frontier import layers


class TestDecisions(unittest.TestCase):
    def test_parallel_edges_and_updated_objectives(self):
        graph = layers(3, [])
        self.assertEqual(evaluate(graph, [0, 0, 0], 5), ((8, 0, 0), 0, 5, (4, 4, 4)))
        self.assertEqual(evaluate(graph, [2, -1, 3], 2).best, 5)

    def test_constant_verdict(self):
        self.assertEqual(evaluate(layers(0, []), [], 0), ((1, 0, 0), 0, 0, ()))
        graph = layers(1, [((), "U"), ((0,), "PF")])
        self.assertEqual(evaluate(graph, [1], 0), ((0, 1, 1), None, None, (0,)))

    def test_repair_ties_and_scope_order(self):
        graph = layers(3, [((2, 0), "FPPU"), ((1,), "PF")])
        self.assertEqual(evaluate(graph, [4, 9, 4], 0), ((2, 1, 5), 1, 1, (1, 0, 1)))
        self.assertEqual(evaluate(graph, [2, 9, 5], 0).repair, 4)
        self.assertEqual(evaluate(layers(3, [((2, 0), "FPFF")]), [0]*3, 0).best, 4)

    def test_reject_misaligned_query(self):
        graph = layers(1, [])
        for weights, origin in [([], 0), ([2], -1), ([2], 2)]:
            with self.assertRaises(ValueError):
                evaluate(graph, weights, origin)


if __name__ == "__main__":
    unittest.main()
