"""Family conversion, payload agreement, and adverse inputs."""

import unittest
from collections import Counter

from consensus import Conflict, consensus, common_payload, pullback
from refine import refine, meet, join


class ConsensusTests(unittest.TestCase):
    def test_upper(self):
        plans = [[(i,), ('x', 1, 1), (3 - i,)] for i in range(4)]
        h = consensus(plans, upper=True)
        self.assertEqual(h.schema, (('x', 4, 4),))
        self.assertEqual(common_payload(h, [b'aaaaa'] * 4), tuple(b'aaaaaaaa'))
        self.assertIsNone(common_payload(h, [b'aaaaa'] * 3 + [b'abaaa']))

    def test_lower(self):
        plans = [[(i, 1, 1)] for i in range(9)]
        w = Counter()
        h = consensus(plans, work=w)
        self.assertEqual(h.schema, ((1,),))
        self.assertEqual(common_payload(h, [b'00'] * 9, work=w), (48,))
        self.assertIsNone(common_payload(h, [b'01'] * 9))
        self.assertEqual(w, Counter(bounds=8, copy_checks=9, equalities=8))

    def test_incompatible(self):
        a = [(None, 1, 0), (1,)]
        b = list(reversed(a))
        for upper, p in [(False, [[(None, 2, 1)], a, b]),
                         (True, [[(1,)], [(0, 1, 1)], [(1, 1, 1)]])]:
            w = Counter()
            self.assertEqual(consensus(p, upper=upper, work=w), Conflict(1, 2))
            self.assertIsNone((join if upper else meet)(p[1], p[2]))
            self.assertLessEqual(w['bounds'], 4)

    def test_single(self):
        p = [(None, 1, 1), (None, 1, 1)]
        for upper in (False, True):
            h = consensus([p], upper=upper)
            self.assertEqual(common_payload(h, [b'abcd']), tuple(b'acbd'))
        self.assertEqual(common_payload(consensus([[], []]), [(), ()]), ())

    def test_input(self):
        with self.assertRaises(ValueError):
            consensus([])
        with self.assertRaises(ValueError):
            common_payload(consensus([[]]), [])
        with self.assertRaises(ValueError):
            pullback(refine([], []), [1])
