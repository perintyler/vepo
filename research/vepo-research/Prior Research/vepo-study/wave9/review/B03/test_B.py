import unittest
from B import frontier

class TestFrontier(unittest.TestCase):
    def test_budget_dominance_and_verdict(self):
        graph = ('P', (((0, 0, 0, 'P', 0, 0), (0, 0, 1, 'P', 2, 4)),))
        self.assertEqual(frontier(graph, 2), ((0, 0, 0), (2, 4, 1)))
        bad = ('P', (((0, 0, 0, 'F', 0, 100),),))
        self.assertEqual(frontier(bad, 5), ())

    def test_constant_failure(self):
        self.assertEqual(frontier(('U', ()), 0), ())

if __name__ == '__main__':
    unittest.main()
