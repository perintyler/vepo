import unittest

from parity import solve, vector
from consortium import check


class Parity(unittest.TestCase):
    def test_separate(self):
        a = (0, 1, 2)
        b = (0, 0, 2)
        c = (0, 1, 0)
        self.assertEqual((vector((b, a)) & vector((c, c), True)).bit_count()%2, 0)
        self.assertEqual((vector((b, b)) & vector((c, c), True)).bit_count()%2, 1)

    def test_dimensions(self):
        for k, r in [(2, 3), (3, 9), (4, 29), (5, 101)]:
            d = tuple(range(k))
            self.assertLessEqual(vector((d, d)).bit_length(), r)
            self.assertEqual(vector((d,)).bit_length(), 2**(k-1))

    def test_switch(self):
        f = ['a', 'b', 'a']
        c, p, stats = solve(3, f, [[(0, 1, 1)], [(1, 2, 1)], [(0, 2, 2), (1, 2, 7)]])
        self.assertEqual(c, 11)
        self.assertIsNone(check(3, f, p))
        self.assertIsNone(solve(2, ['x'], [[]]))
