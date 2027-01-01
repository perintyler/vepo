import unittest
from itertools import product

from guards import Guard, Leaf, Plan, compile_edits, compose, delete, put
from unions import Recovery, complete


class Unions(unittest.TestCase):
    def test_directed_square(self):
        lo = (1, 2, 4, 8)
        hi = (3, 6, 12, 9)
        self.assertEqual(len(complete(lo, hi).labels), 9)
        for x in range(16):
            tested = x | (x << 1 & 15) | (x >> 3)
            self.assertTrue(any(x & ~k == k & ~tested == 0 for k in (0, *hi, 15)))
        for rows in product(*zip(lo, hi)):
            unions = {0}
            for row in rows:
                unions |= {v | row for v in unions}
            self.assertGreaterEqual(len(unions), 9)

    def test_reverts(self):
        v = Leaf(0o100644, b'v')
        jobs = [Plan((b'x',), (), ()), put(b'x', v, Guard.ABSENT), delete(b'x', v)]
        code = Recovery(jobs)
        self.assertEqual(len(code.rank), 2)
        for i in range(4):
            label = code.tag((1 << i)-1)
            self.assertEqual(compose(compile_edits(jobs[:i]), code.repair(label)), code.target)
        self.assertEqual(len(Recovery(jobs[:1]).rank), 1)
        with self.assertRaises(ValueError):
            code.tag(2)

    def test_validation(self):
        with self.assertRaises(ValueError):
            complete([2], [1])
        with self.assertRaises(OverflowError):
            complete([1, 2], [1, 2], 1)
        self.assertEqual(complete([1, 2], [3, 3]).labels, (0, 3))
