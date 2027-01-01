from unittest import TestCase

from consider import Maximal


class MaximalTests(TestCase):
    def test_split(self):
        self.assertEqual(Maximal([[1, 3], [3, 2]]).orders, ((1, 2),))

    def test_cross(self):
        a = (1, 3, 4, 8)
        b = (1, 2, 4, 12)
        self.assertEqual(set(Maximal([a,b]).orders), {a,b,(1,6,4,9)})

    def test_empty(self):
        self.assertEqual(Maximal([]).orders, ())

    def test_budget(self):
        self.assertRaises(OverflowError, Maximal, [[1, 3], [3, 2]], 0)

    def test_adaptive(self):
        from antichain import Frontier
        d = [1, 2, 4, 11, 22, 37]
        f = Frontier(d, [0]*3+[1]*3, range(6), 2)
        self.assertEqual(len(f.states), 3)
        self.assertEqual(Maximal([s.order for s in f.states]).orders, (tuple(d),))
