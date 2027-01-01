"""Test compact word implications and essential probes."""

import unittest

from orbit import partition, separate, orbit_suite, alignments


class OrbitTests(unittest.TestCase):
    def test_periods(self):
        n = (1 << 140) + 7
        v = partition(n, [(0, 10, n - 10), (0, 15, n - 15)])
        self.assertEqual(v.classes, 5)
        self.assertEqual(v.label(n - 1), v.label((n - 1) % 5))

    def test_static(self):
        p = partition(16, [(3, 14, 2), (10, 3, 2)])
        self.assertEqual(p.classes, 12)
        self.assertEqual(len({p.label(i) for i in range(16)}), 12)
        for i in (3, 4):
            self.assertEqual(p.label(i), p.label(i + 7))
            self.assertEqual(p.label(i), p.label(i + 11))

    def test_separator(self):
        n = 1 << 120
        known = [(0, n, n - 1)]
        self.assertIsNone(separate(2*n, known, [(n + 2, 2, n - 3)]))
        witness = separate(2*n, known, [(0, n, n)])
        self.assertEqual(witness.left, n - 1)
        self.assertNotEqual(witness.bit(n - 1), witness.bit(2*n - 1))

    def test_align(self):
        a = [(None, 0, 11), (1,)]
        b = [(1,), (None, 0, 11)]
        n, rules = alignments(a, b, [frozenset(), frozenset([None])])
        self.assertEqual(n, 24)
        self.assertEqual(rules[frozenset()], ((11, 12, 1),))
        self.assertEqual(len(orbit_suite(a, b).settings), 2)
        known = rules[frozenset([None])]
        self.assertIsNotNone(separate(n, known, rules[frozenset()]))
        self.assertEqual(orbit_suite(a, [(2,)]).settings, (set(),))

    def test_extremes(self):
        d = 1 << 90
        a = [(i, d, d + 1) for i in range(8)]
        self.assertEqual(orbit_suite(a, a).settings, (set(), set(range(8))))
        self.assertEqual(orbit_suite([], []).settings, ())

    def test_invalid(self):
        with self.assertRaises(ValueError):
            partition(1, [(0, 1, 1)])
        with self.assertRaises(OverflowError):
            partition(4, [(0, 1, 3)], limit=1)
        with self.assertRaises(IndexError):
            partition(0, []).label(0)
