"""Physical byte encoding and thresholded alignment."""

from collections import Counter
from struct import pack
import unittest

from ribbon import compile_blob, decode, encode, render


class RibbonTests(unittest.TestCase):
    def test_format(self):
        p = [(b'pre',), (9, b'a', b'bc'), (b'end',)]
        blob = b'RBN1' + pack('>IIIII', 1, 9, 3, 1, 2) + b'preabcend'
        self.assertEqual(encode(p), blob)
        self.assertEqual(list(decode(blob)), p)
        self.assertEqual(render(blob, ()), b'preaend')
        self.assertEqual(render(blob, [9]), b'prebcend')

    def test_break_even(self):
        for n in (15, 16, 17, 200):
            p = [(2, b'a' + b'x' * n + b'b', b'b' + b'x' * n + b'a')]
            blob = compile_blob(p)
            self.assertEqual(len(encode(p)) - len(blob), max(n - 16, 0))
            for s in ((), (2,)):
                self.assertEqual(render(blob, s), render(encode(p), s))

    def test_independent(self):
        p = [(0, b'aa', b'ab'), (1, b'', b''), (2, b'xx', b'yxx')]
        blob = compile_blob(p, max_matches=0)
        self.assertEqual(len(blob), 8 + 32 + 6)
        self.assertEqual(render(blob, (2,)), b'aayxx')
        self.assertEqual(render(blob, (0, 1)), b'abxx')

    def test_overlap(self):
        p = [(5, b'ax' + b'z' * 18 + b'a', b'b' + b'z' * 17 + b'x' + b'z' * 17 + b'b')]
        w = Counter()
        blob = compile_blob(p, work=w)
        self.assertEqual(len(encode(p)) - len(blob), 2)
        self.assertGreater(w['matches'], 1)
        self.assertEqual(render(blob, (5,)), p[0][2])

    def test_limits(self):
        with self.assertRaises(OverflowError):
            compile_blob([(1, b'x' + b'a' * 100 + b'x', b'y' + b'a' * 100 + b'y')],
                         max_matches=500)
        p = [(1, b'', b'x'), (1, b'y', b'')]
        self.assertEqual(render(encode(p), (1,)), b'x')
        with self.assertRaises(ValueError):
            compile_blob(p)
        with self.assertRaises(ValueError):
            encode([(2**32, b'', b'')])
        with self.assertRaises(ValueError):
            encode([('text',)])

    def test_bad_descriptor(self):
        blob = encode([(0, b'a', b'b')])
        for invalid in (b'', b'xxxx' + blob[4:], blob[:9], blob[:-1]):
            with self.assertRaises(ValueError):
                render(invalid, ())
