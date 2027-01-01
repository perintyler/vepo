import unittest
from flags import solve, bound
from consortium import check


class Flags(unittest.TestCase):
    def test_switch(self):
        f = ['a', 'b', 'a']
        z = solve(3, f, [[(0, 1, 1)], [(1, 2, 1)], [(0, 2, 2), (1, 2, 7)]])
        self.assertIsNone(check(3, f, z.probes))
        self.assertEqual(z.cost, 11)

    def test_counts(self):
        self.assertEqual(bound(4, 3), 154)
        self.assertEqual(bound(5, 1), 52)

    def test_missing(self):
        self.assertIsNone(solve(2, ['a'], [[]]))
        self.assertEqual(solve(2, [''], [[]]).cost, 0)
        self.assertEqual(solve(1, ['a'], [[]]).cost, 0)
