"""Exact shape transport and conditional bounds."""

import unittest

from refine import Failure, join, meet, normal, refine


class RefineTests(unittest.TestCase):
    def test_order(self):
        p = [(3,)]
        q = [(0, 1, 1), (2,)]
        r = [(0, 3, 3)]
        self.assertEqual(refine(p, r).apply(b'abc'), tuple(b'abcabc'))
        self.assertEqual(refine(p, r), refine(p, q).then(refine(q, r)))
        self.assertEqual(join(p, q), tuple(q))
        self.assertEqual(meet(r, q), tuple(q))
        self.assertIsInstance(refine(q, p), Failure)

    def test_no_upper(self):
        a, b = [(0, 1, 1)], [(1, 1, 1)]
        self.assertIsNone(join(a, b))
        self.assertEqual(meet(a, b), ((1,),))

    def test_no_lower(self):
        a = [(None, 0, 1), (1,), (None, 1, 0)]
        b = list(reversed(a))
        self.assertIsNone(meet(a, b))
        self.assertEqual(join(a, b), ((None, 2, 2),))

    def test_guards(self):
        a = [('x', 0, 1), ('y', 0, 1)]
        h = refine(a, reversed(a))
        self.assertEqual(h.slot, 0)
        self.assertEqual(h.settings, ({'x', 'y'}, {'y'}))
        self.assertIsNone(join(a, a[::-1]))
        self.assertEqual(refine(a, []).slot, None)

    def test_mutual(self):
        a = [(None, 1, 1), (0,), (None, 1, 1)]
        b = normal(a)
        self.assertEqual(b, ((None, 2, 2),))
        self.assertEqual(refine(a, b).apply(b'abcd'), tuple(b'acbd'))
        self.assertEqual(refine(a, b).then(refine(b, a)), refine(a, a))

    def test_binary(self):
        n = 1 << 500
        p = [(n,), ('a', n, 1), (1,)]
        q = [('b', n, n), ('a', n, 1), (1,)]
        self.assertEqual(meet(p, q), tuple(p))
        self.assertEqual(join(p, q), tuple(q))
        self.assertEqual(refine(p, q).output_size, 3*n + 2)
        self.assertEqual(meet([], []), ())
        self.assertEqual(join([], []), ())

    def test_bad(self):
        with self.assertRaises(ValueError):
            refine([(True,)], [])
        with self.assertRaises(ValueError):
            join([], [('x', 1)])
        with self.assertRaises(ValueError):
            refine([], []).apply(b'x')
