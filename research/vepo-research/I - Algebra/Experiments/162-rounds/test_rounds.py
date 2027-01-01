import unittest

from rounds import frontier
from test_itinerary import instance


class Rounds(unittest.TestCase):
    def test_serial(self):
        z = instance([(0, 1), (3, 4)], [(1, 2), (2, 3)])
        self.assertEqual([(p.work, p.depth) for p in frontier(z, 1)], [(7, 7)])
        self.assertEqual([(p.work, p.depth) for p in frontier(z, 2)], [(7, 7), (8, 4)])

    def test_reverse(self):
        z = instance([(0, 1), (3, 0)], [(1, 2), (2, 3)])
        self.assertEqual([(p.work, p.depth) for p in frontier(z, 5)], [(7, 5), (8, 3)])

    def test_unreachable(self):
        z = instance([(0, 1), (3, 4)], [])
        self.assertEqual([(p.work, p.depth) for p in frontier(z, 2)], [(6, 3)])
