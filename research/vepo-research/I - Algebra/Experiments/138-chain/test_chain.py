from unittest import TestCase

from chain import intervals, recover, writes


class ChainTests(TestCase):
    def test_poset(self):
        z = recover(3, 3, [(0, 2), (1, 2)], 2, lambda x: x[1]*x[2]+7*x[0])
        self.assertEqual(z.queries, 9)
        self.assertEqual(z.price((1, 0, 2)), 7)

    def test_scope_limit(self):
        # Interaction on incomparable jobs, invisible on chronological quotes.
        z = recover(2, 2, [], 2, lambda x: int(x[0] > x[1]))
        self.assertEqual(z.coefficients, {})
        self.assertEqual(z.price((1, 0)), 0)

    def test_returns(self):
        w = writes([[('p', i % 2, 1-i % 2)] for i in range(3)])
        self.assertEqual(w.splits, ((0, 1, 2), (0, 2, -2), (1, 2, 2)))
        self.assertEqual(w.price([0, 0, 1]), 1)
        self.assertEqual(w.price([0, 1, 2]), 3)
        self.assertIsNone(w.price([1, 0, 2]))
        self.assertEqual(writes([]).price([]), 0)

    def test_intervals(self):
        z = intervals(3, lambda i, j: (j-i+1)**2)
        self.assertEqual(z[0, 2], 2)
        self.assertEqual(z[0, 0], 1)
        with self.assertRaises(ValueError):
            writes([[(0, 'a', 'b')], [(0, 'a', 'c')]])
