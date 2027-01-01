import unittest

from guards import Guard, Leaf, Original, Plan, compile_edits, put
from mixed import minimum

A = Leaf(7, b'x')
B = Leaf(8, b'y')


class Mixed(unittest.TestCase):
    def test_direct(self):
        self.assertEqual(minimum(put(b'r', A)).atoms, (put(b'r', A),))

    def test_drop(self):
        p = Plan((b'r',), ((b'r/x', Guard.PRESENT),), ((b'r/y', B),))
        self.assertEqual(len(minimum(p).atoms), 3)

    def test_optional(self):
        p = Plan((b'r',), ((b'r/x', Guard.ANY),), ((b'r/y', B),))
        self.assertEqual(len(minimum(p).atoms), 3)

    def test_mixed(self):
        p = Plan((b'r', b's'), ((b'r/x', Guard.PRESENT), (b'r/y', A),
                                 (b's/x', Guard.ANY), (b's/y', Guard.PRESENT)),
                 ((b'r/y', B), (b's/x', A), (b's/y', Original(b'r/x'))))
        self.assertEqual(compile_edits(minimum(p).atoms), p)
