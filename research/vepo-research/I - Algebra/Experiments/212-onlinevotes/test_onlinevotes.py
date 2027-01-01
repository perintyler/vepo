from unittest import TestCase

from channels import Channels
from onlinevotes import Batcher, compile_stream


class OnlineVotes(TestCase):
    def test_same_ideal(self):
        rows = [(0, 0, 1, 5), (0, 1, 2, 2), (0, 2, 8, 8)]
        for order, counts in [([0, 1, 2, 3], [0, 1, 0, 1]),
                              ([1, 0, 3, 2], [1, 0, 1, 0])]:
            a = Batcher(rows)
            self.assertEqual([len(a.step(i)) for i in order], counts)

    def test_tied(self):
        a = Batcher([(0, 2, 1, 3), (0, 1, 2, 2)])
        a.step(0)
        self.assertEqual(a.step(1), {0: 0})
        self.assertRaises(ValueError, a.step, 1)

    def test_frontier(self):
        down = [1, 3, 7]
        a = compile_stream(down, Channels(down, [0, 0, 1], range(3)))
        self.assertEqual(a.step(0), {})
        self.assertEqual(a.step(1), {(0, 1): 0})
        self.assertEqual(a.visits, 1)
