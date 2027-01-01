"""Legal comparison tests for fixed words."""

import unittest
from collections import Counter

from ideal import ideal_comparisons


class IdealTests(unittest.TestCase):
    def test_transport(self):
        p = [(0, 1, 0), (1, 0, 1)]
        s = ideal_comparisons(p, p[::-1], [(1, 0)])
        self.assertEqual(s, (set(), {0, 1}))
        self.assertEqual(len(ideal_comparisons(p, p[::-1], [])), 4)

    def test_hidden(self):
        # ab -> ab plus a nonempty prerequisite, distinguished jointly.
        p = [(1, 0, 1), (2, 0, 1)]
        t = ideal_comparisons(p, p[::-1], [(1, 0), (2, 0)])
        self.assertIn({0, 1, 2}, t)

    def test_repeated(self):
        w = [('y', 1, 0), ('z', 0, 1), ('y', 0, 1), ('z', 1, 0)]
        a = [(2,)] + w
        b = [('x', 2, 0)] + w + [('x', 0, 2)]
        s = ideal_comparisons(a, b, [('x', 'pre')])
        self.assertIn({'x', 'y', 'z', 'pre'}, s)

    def test_budget(self):
        a = [(1, 0, 1), (2, 0, 1)]
        with self.assertRaises(OverflowError):
            ideal_comparisons(a, a[::-1], [], limit=1)
        w = Counter()
        s = ideal_comparisons(a, a[::-1], [], max_shift=0, work=w)
        self.assertEqual(w['width_fallback'], 1)
        self.assertEqual(len(s), 4)

    def test_lengths(self):
        self.assertEqual(ideal_comparisons([(2, 0, 1)], [(1, 0, 1)], [(2, 1)]),
                         ({1},))
        with self.assertRaises(ValueError):
            ideal_comparisons([], [], [(1, 2), (2, 1)])
