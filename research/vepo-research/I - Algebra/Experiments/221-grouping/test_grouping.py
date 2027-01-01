from unittest import TestCase

from grouping import optimize, peel, possible


class GroupingTests(TestCase):
    def test_cycle(self):
        up = [1, 2, 4]
        rows = [(1, 3), (2, 6), (4, 5)]
        self.assertIsNone(peel(up, [rows]))
        self.assertFalse(possible(up, rows))
        for i in range(3):
            self.assertTrue(possible(up, rows[:i]+rows[i+1:]))

    def test_pair(self):
        d = [1, 2, 4, 11, 21]
        z = optimize(d, [0, 0, 0, 1, 1], range(5))
        self.assertEqual(z.price, 1)
        self.assertTrue(z.exact)

    def test_cap(self):
        z = optimize([1, 2, 4, 11, 21], [0, 0, 0, 1, 1], range(5), 0)
        self.assertFalse(z.exact)
        self.assertEqual(z.price, 2)
