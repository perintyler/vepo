import unittest

from syncprice import balanced, clique


class SyncPrice(unittest.TestCase):
    def test_balanced(self):
        for n in range(1, 20):
            for b in range(1, n+1):
                plan = balanced(n, b)
                rows = [g for g in plan.groups for _ in range(g.bit_count())]
                self.assertEqual(clique(rows), 1 << b)
                self.assertEqual(plan.cost, sum(row.bit_count() for row in rows))
                for i in range(n):
                    self.assertEqual(plan.tests(plan.label(1 << i)), rows[i])

    def test_direction(self):
        self.assertEqual(clique((1, 3)), 3)
        self.assertEqual(clique((3, 3)), 2)
        self.assertEqual(clique((1, 2)), 4)
        self.assertEqual(balanced(5, 2).cost, 13)

    def test_errors(self):
        with self.assertRaises(ValueError):
            clique((2, 1))
        with self.assertRaises(OverflowError):
            clique((1, 2), budget=1)
        with self.assertRaises(ValueError):
            balanced(1, 0)
