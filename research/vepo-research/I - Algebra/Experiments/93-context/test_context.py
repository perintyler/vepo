"""Restricted decision settings for universal shape conversion."""

import unittest

from context import Copy, context_suite, contextual, ideal_suite, obstruction
from refine import Failure


class ContextTests(unittest.TestCase):
    def test_order(self):
        p = [('x', 1, 0), ('y', 0, 1)]
        q = p[::-1]
        s = ideal_suite('xy', [('y', 'x')])
        self.assertEqual(contextual(p, q, s).apply(b'ab'), (98, 97))
        self.assertIsInstance(contextual(p, q, ideal_suite('xy', [])), Failure)

    def test_residual(self):
        sample = ['x', 'y', 'z']
        family = ['', *sample]
        p, q = obstruction('xyz', family, sample)
        self.assertIsInstance(contextual(p, q, sample), Copy)
        self.assertIsInstance(contextual(p, q, family), Failure)

    def test_unseen(self):
        p = [('x', 1, 10)]
        q = [(1,), ('x', 0, 2)]
        self.assertEqual(contextual(p, q, ['']).apply(b'abcdefghijk', 0), (97, 0, 0))
        self.assertEqual(contextual([], [(4,)], []).apply([], 0), (0,) * 4)

    def test_scale(self):
        n = 1 << 200
        p = [(i, n, n) for i in range(20)]
        q = [(i, 0, n) for i in range(20)] + [(i, n, 0) for i in range(20)]
        keys = list(range(20))
        masks = ideal_suite(keys, zip(keys[1:], keys))
        self.assertEqual(len(masks), 21)
        self.assertEqual(len(contextual(p, q, masks).spans), 40)

    def test_basis(self):
        family = [set(i for i in range(4) if b >> i & 1) for b in range(16)]
        basis = context_suite(range(4), family)
        self.assertEqual(len(basis), 11)
        self.assertIsNone(obstruction(range(4), family, basis))

    def test_errors(self):
        with self.assertRaises(ValueError):
            ideal_suite('xy', [('x', 'y'), ('y', 'x')])
        with self.assertRaises(ValueError):
            context_suite('xy', ['z'])
        with self.assertRaises(ValueError):
            obstruction('xy', ['x'], ['y'])
