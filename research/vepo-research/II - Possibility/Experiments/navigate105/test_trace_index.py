"""Exhaustive small indices, witnesses and deliberately loose matchings."""

from collections import Counter
import unittest

from guarded_reach import Diagram
from route_bounds import direct, matching, prove, verify_maximum
from trace_index import LabelIndex, Router, correction, eliminate


class IndexTests(unittest.TestCase):
    def test_skip_and_guard(self):
        d = Diagram(5)
        labels = LabelIndex(d, [1, 1, d.literal(1), 0, 1], d.literal(-2))
        expected = sorted((x for x in range(32) if not x & 10 and (x & 1 or not x & 4)),
                          key=lambda x: format(x, "05b")[::-1])
        self.assertEqual([labels.read(k) for k in range(labels.size)], expected)
        for k, x in enumerate(expected):
            self.assertEqual(labels.rank(x), k)
        for x in set(range(-1, 33)) - set(expected):
            with self.assertRaises(ValueError):
                labels.rank(x)
        for k in [-1, labels.size]:
            with self.assertRaises(IndexError):
                labels.read(k)

    def test_zero_digits(self):
        t = Router(0, {b"main": 0}, [[]], [0], {}, False)
        self.assertEqual(t.size, 1)
        self.assertEqual(t.address(0), 0)
        verify_maximum(t, [[]], [0], 0, 1)

    def test_elimination(self):
        forms = {8: 7, 16: 5, 32: 3}
        steps = eliminate(forms, 56, 7)
        for x in range(0, 64, 8):
            delta = correction(steps, x)
            self.assertLess(delta, 8)
            self.assertEqual(sum(b for b, r in forms.items() if (delta & r).bit_count() % 2), x)
        with self.assertRaises(ValueError):
            eliminate(forms, 56, 3)

    def test_inverse_and_routes(self):
        g, m = [[], []], [1, 2]
        t = Router(2, {b"main": 0, b"other": 1}, g, m, {2: 1}, False)
        self.assertEqual([t.anchor(i) for i in range(t.size)], [0, 3])
        for x in range(4):
            self.assertEqual(t.route(b"main", x), x & 1)
            self.assertEqual(t.route(b"other", x), x >> 1)
        verify_maximum(t, g, m, 1, 2)
        for x in (-1, 1, 2, 4):
            with self.assertRaises(ValueError):
                t.address(x)
        with self.assertRaises(ValueError):
            t.route(b"other", 4)
        with self.assertRaises(KeyError):
            t.route(b"absent", 0)
        with self.assertRaises(IndexError):
            t.anchor(-1)

    def test_adaptive_cycle(self):
        # Unconditional return lets the second root read both bits, so the
        # three primary traces cannot cover all four secondary traces.
        with self.assertRaises(AssertionError):
            Router(2, {b"main": 0, b"other": 1}, [[(1, 1)], [(0, 0)]], [1, 2], {2: 1}, False)
        g, m = [[(1, 1)], [(1, 2)]], [1, 2]
        t = Router(2, {b"main": 0, b"other": 1}, g, m, {2: 1}, False)
        self.assertEqual(t.size, 3)
        for x in range(4):
            self.assertEqual(direct(t, g, m, x), [3 if x & 1 else 1, 2])
            for name, i in t.ids.items():
                y = t.anchor(t.route(name, x))
                self.assertFalse((x ^ y) & direct(t, g, m, x)[i])

    def test_common_need(self):
        # Each plan can reach two words. Their common choice forces agreement.
        self.assertEqual(matching([[0, 1], [0, 1]], Counter()), 2)
        table = [(1, [(0, 0), (1, 1)])] * 2
        work = Counter()
        prove(table, 1, work)
        self.assertEqual(work["states"], 3)
        with self.assertRaises(ValueError):
            prove(table, 0, Counter())
