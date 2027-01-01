from unittest import TestCase

from blind import cyclic, square, table
from warm import Warm


class Blind(TestCase):
    def test_chain(self):
        d = [(1 << (i+1))-1 for i in range(10)]
        h = Warm(d, sum(1 << i for i in range(0, 10, 2)))
        wrong = (1, 2, 3, 4, 2, 1)
        self.assertTrue(all(wrong[i] != wrong[j] for i, s in enumerate(square(h.edges))
                            for j in range(6) if s >> j & 1))
        self.assertRaises(ValueError, table, h, wrong)
        table(h, (0, 1, 2, 0, 1, 2))

    def test_product(self):
        self.assertEqual(cyclic((2, 2, 1), (0, 1, 1)), (0, 2, 1))
        self.assertRaises(ValueError, cyclic, (), (0,))
