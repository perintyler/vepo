from unittest import TestCase

from optima import Filter, autonomy, recover


class RecoveryTests(TestCase):
    def test_equality(self):
        z = recover([[0, 0]]*2, [(0, 1, 1)], [0, 0], 1, [[0]])
        self.assertTrue(z.exact)
        a = autonomy(z)
        self.assertEqual((a.schedules, a.volume, a.largest), (2, 1, 2))
        with self.assertRaises(OverflowError):
            autonomy(z, limit=2)

    def test_pure(self):
        z = recover([[7, 7, 7]]*5, [], [0]*5, 1, [])
        a = autonomy(z)
        self.assertEqual((a.schedules, a.volume, a.largest, a.tested), (243, 243, 1, 0))
        with self.assertRaises(ValueError):
            recover([[0, 1]], [], [1], 1, [])

    def test_order(self):
        z = recover([[0, 0]]*2, [(0, 1, 0)], [0, 0], 1, [[0]])
        self.assertFalse(z.accepts((1, 0)))
        self.assertFalse(z.accepts((1,)))
        a = autonomy(z)
        self.assertEqual((a.schedules, a.volume, a.largest), (3, 2, 2))

    def test_abstain(self):
        with self.assertRaises(ValueError):
            autonomy(Filter(0, 2, 9, False, (), {}))
