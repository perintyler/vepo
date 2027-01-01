from unittest import TestCase

from antichain import Frontier


class AntichainTest(TestCase):
    def test_merges(self):
        d = [1, 2, 4, 11, 21]
        a = [0, 0, 0, 1, 1]
        x = Frontier(d, a, range(5), 2)
        self.assertEqual(sorted((s.price, s.added()) for s in x.states), [(1, 4), (2, 0)])

    def test_empty(self):
        self.assertFalse(Frontier([1, 3], [0, 1], [0, 1], 0).states)

    def test_cycle(self):
        d = [1, 2, 4, 11, 22, 37]
        self.assertFalse(Frontier(d, [0]*3+[1]*3, range(6), 1).states)
