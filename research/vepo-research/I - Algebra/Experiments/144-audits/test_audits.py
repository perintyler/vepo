from dataclasses import replace
import unittest

from audits import Bundle, optimize, verify, lifetimes


class Audits(unittest.TestCase):
    def test_trusted(self):
        r = lifetimes(['ab','b','a'])
        b = [Bundle('end', j, frozenset({t}), 0)
             for t, (_, j, _) in enumerate(r) if j < 2]
        z = optimize(r, [1]*3, b)
        self.assertTrue(verify(r, [1]*3, b, z))
        self.assertEqual(z.snapshots, (2,))
        self.assertFalse(verify(r, [1]*3, b, replace(z, packing=(0,)*len(r))))

    def test_nesting(self):
        r = [(0, 0, k) for k in 'abc']
        b = [Bundle('start', 0, frozenset(s), c)
             for s, c in [([0, 1, 2], 7), ([1, 2], 2), ([0], 3)]]
        z = optimize(r, [8], b)
        self.assertEqual(z.price, 5)
        self.assertTrue(verify(r, [8], b, z))
        with self.assertRaises(ValueError):
            optimize(r, [8], b+[Bundle('start', 0, frozenset([0, 1]), 1)])

    def test_zero(self):
        r = [(0, 1, 'x')]
        z = optimize(r, [0, 2])
        self.assertTrue(verify(r, [0, 2], [], z))
        self.assertEqual(z.price, 0)
        self.assertEqual(optimize([], []).price, 0)
