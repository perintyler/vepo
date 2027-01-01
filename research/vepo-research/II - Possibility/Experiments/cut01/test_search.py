"""Run python3.13 -B -m unittest discover in this directory."""
import unittest
from itertools import product
from interval import compile_literal


class TestSearch(unittest.TestCase):
    def test_skipped_bits_still_earn_gain(self):
        graph = compile_literal(b'aa', [(b'', b'a')]*2 + [(b'', b'b')], (2,1,0))
        self.assertEqual(graph.support(), [0,1])
        self.assertEqual(graph.optimize([(1,2),(1,2),(0,3)], 1)[0],
                         [(0,3,4),(1,5,5)])

    def test_barrier(self):
        options = [(b'ab', None), (None, b''), (b'c', b'abc')]
        for order in ((0,1,2), (2,0,1), (1,2,0)):
            g = compile_literal(b'abc', options, order)
            self.assertEqual([g.verdict(i) for i in range(8)], list('UUFUFFFF'))
            self.assertEqual(g.optimize([(1,1)]*3, 2)[0], [])

    def test_boundary(self):
        for m in (1,2,3):
            for pattern in product(b'ab', repeat=m):
                pairs = [(b'',b'ab'),(b'a',b''),(b'b',b'a'),(b'ba',b'')]
                g = compile_literal(bytes(pattern), pairs, (1,3,0,2))
                for x in range(16):
                    doc = b''.join(pair[x>>i&1] for i,pair in enumerate(pairs))
                    self.assertEqual(g.verdict(x), 'F' if bytes(pattern) in doc else 'P')

    def test_cut(self):
        pairs = [(b'',b'0'),(b'',b'00'),(b'',b'0'),(b'1',b'001')]*4
        a = [2,3,4,5,10,11,12,13]
        g = compile_literal(b'0000', pairs, a+[i for i in range(16) if i not in a])
        self.assertEqual(len(g.layers[8]), 256)
        self.assertEqual(g.counts(), dict(P=10000, U=0, F=55536))
