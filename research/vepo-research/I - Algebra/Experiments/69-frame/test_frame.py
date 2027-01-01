"""Optimal literal grouping and absorption for binary plans."""

import unittest

from binary_normal import normalize_binary
from frame import frame_binary


def cost(plan, h):
    return sum(h + sum(map(len, g)) for g in plan)


class FramingTests(unittest.TestCase):
    def check(self, plan, h, expected):
        got = frame_binary(plan, h)
        self.assertEqual(normalize_binary(plan), normalize_binary(got))
        self.assertEqual(cost(got, h), expected)

    def test_empty_and_fixed(self):
        self.check([], 3, 0)
        self.check([('',)], 3, 0)
        self.check([('abc',), ('de',)], 3, 8)
        self.check([('x', 'x'), ('y',)], 3, 7)
        self.check([('abcde', 'abcde')], 3, 11)

    def test_carry(self):
        self.check([('a',), ('x', 'y'), ('b',)], 3, 9)
        self.check([('abcd',), ('x', 'y'), ('e',)], 3, 14)

    def test_rotate(self):
        # Put the optional against the left boundary of the periodic chunk.
        self.check([('x', 'z'), ('ab',), ('', 'ab'), ('cccc',)], 3, 19)

    def test_commuting(self):
        self.check([('', 'abab'), ('', 'ab'), ('ab',)], 4, 18)

    def test_bytes(self):
        plan = [(('line',),), (('a',), ('b',))]
        self.assertEqual(len(frame_binary(plan, 3)), 1)
        self.assertEqual(len(frame_binary(plan, 3, token_cost=len)), 2)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            frame_binary([('a',)], 0)
        with self.assertRaises(ValueError):
            frame_binary([('a',)], 1, token_cost=lambda _: -1)
