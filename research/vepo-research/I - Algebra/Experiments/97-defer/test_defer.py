"""Deferred rank queries with bounded work."""

from collections import Counter
import unittest

from defer import Deferred
from surgery import Index


def path(n):
    return Index(n, tuple(range(n - 1)), tuple((i, i+1, i) for i in range(n-1)), None)


class DeferTests(unittest.TestCase):
    def test_necessary(self):
        h = Deferred(path(4), 'abaa', budget=3)
        self.assertEqual(h.pending, 1)
        self.assertEqual(h.replace(3, 'a'), 0)
        self.assertIsNone(h.replace(1, 'a'))
        self.assertEqual(h.work['peak'], 3)

    def test_spike(self):
        for b in (2, 3, 8, None):
            n = 128
            w = Counter()
            h = Deferred(path(n), [1] + [0]*(n-1), budget=b, work=w)
            self.assertEqual(h.earliest(), 0)
            self.assertIsNone(h.replace(0, 0))
            self.assertEqual(w['peak'], b-1 if b else n-1)
            self.assertEqual(h.pending, 0)

    def test_empty(self):
        h = Deferred(Index(0, (7,), (), 0), [])
        self.assertEqual(h.batch([]), 7)
        self.assertIsNone(Deferred(path(1), [None]).earliest())

    def test_batch(self):
        h = Deferred(path(7), 'abcdefg')
        with self.assertRaises(IndexError):
            h.batch([(0, 'b'), (-1, 'a')])
        self.assertEqual(h.earliest(), 0)
        self.assertIsNone(h.batch([(0, 'x'), *enumerate('aaaaaaa')]))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Deferred(path(3), 'abc', budget=1)
        with self.assertRaises(ValueError):
            Deferred(path(3), 'ab')
