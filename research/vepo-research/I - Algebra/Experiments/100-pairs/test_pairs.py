import unittest

from footprints import Footprints
from pairs import PairAudit


class PairTests(unittest.TestCase):
    def test_star(self):
        audit = PairAudit(5, [(0, 1), (0, 2), (0, 3)], [None, False, False, False, None])
        self.assertEqual(audit.needed(), 0)
        for i in range(1, 4):
            self.assertEqual(audit.step([0, i], lambda j: True), i == 3)

    def test_same_edge_twice(self):
        audit = PairAudit(3, [(0, 1), (1,), (1, 0)], [False, False, None])
        self.assertEqual(audit.needed(), 1)
        self.assertFalse(audit.repair(lambda i: True))
        self.assertFalse(audit.step([1], lambda i: True))
        self.assertTrue(audit.step([0, 1], lambda i: True))

    def test_single_and_fixed(self):
        s = [False, None, None]
        self.assertEqual(PairAudit(3, [(0,)], s).needed(), 1)
        self.assertEqual(PairAudit(3, [(1, 2)], s).needed(), 0)
        self.assertTrue(PairAudit(0, []).repair(None))

    def test_prefix_failure(self):
        edges = [(0, 1), (0, 2), (1, 3)]
        self.assertEqual(PairAudit(4, edges, [False, None, True, False]).needed(), 0)
        self.assertEqual(PairAudit(2, [(0, 1), (0,), (1,)], [False, None]).needed(), 0)
        self.assertFalse(Footprints([0, 0, 1, 1], edges, 2).viable([0, 3], [1]))

    def test_guards(self):
        with self.assertRaises(ValueError):
            PairAudit(3, [(0, 1, 2)])
        audit = PairAudit(3, [(0, 1)])
        with self.assertRaises(ValueError):
            audit.step([0, 1], lambda i: True)
        with self.assertRaises(ValueError):
            audit.repair(lambda i: 1)
        audit.repair(lambda i: True)
        with self.assertRaises(ValueError):
            audit.step([0, 2], lambda i: True)
        with self.assertRaises(IndexError):
            audit.step([True], lambda i: True)
