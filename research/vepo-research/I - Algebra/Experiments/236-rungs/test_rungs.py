import unittest

from rungs import plan, records


class Rungs(unittest.TestCase):
    def test_two_chains(self):
        d = [1, 3, 7, 8, 24, 56]
        p = plan(d)
        self.assertEqual(len(p.records), 2)
        self.assertEqual(tuple(records(p.producer, p.consumer)), p.records)

    def test_reverse(self):
        self.assertEqual(plan([7, 6, 4]).records, (2, 1, 0))
        self.assertEqual(plan([]).records, ())

    def test_isolate(self):
        self.assertEqual(plan([1, 2, 6, 14]).records, (0,))
