import unittest

from locality import solve
from test_tiers import instance


class Locality(unittest.TestCase):
    def test_triangle(self):
        plan = instance(3, [(i, j) for i in range(3) for j in range(3)])
        for deadline, work in [(7, 18), (9, 18), (10, 16)]:
            result = solve(plan, deadline)
            self.assertTrue(result.exact)
            self.assertEqual(result.schedule.work, work)
            self.assertLessEqual(result.schedule.depth, deadline)

    def test_partial(self):
        plan = instance(2, [(0, 1), (1, 0)]*2+[(1, 1)])
        result = solve(plan, 7)
        self.assertEqual(result.schedule.work-result.lower, 2)

    def test_self(self):
        plan = instance(2, [(0, 0), (1, 1)]*2)
        self.assertTrue(solve(plan, 7).exact)
