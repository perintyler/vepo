import unittest

from events import minimum
from guards import Plan, Leaf, put

A = Leaf(0o100644, b'1')
B = Leaf(0o100755, b'1')


class Events(unittest.TestCase):
    def test_separate(self):
        row = ((b'a/x', A), (b'b/y', B))
        z = minimum(Plan((b'a', b'b'), row, row), A)
        self.assertEqual(len(z.atoms), 4)

    def test_swap(self):
        p = Plan((b'a', b'b'), ((b'a/x', A), (b'b/y', B)),
                 ((b'a/z', B), (b'b/z', A)))
        z = minimum(p, A)
        self.assertEqual(z.events, 8)
        self.assertGreaterEqual(len(z.atoms), 4)

    def test_shape(self):
        self.assertEqual(len(minimum(Plan((b'a',), ((b'a', A),), ((b'a/b/c', A),)), B).atoms), 1)
        self.assertEqual(len(minimum(Plan(), A).atoms), 0)
        with self.assertRaises(ValueError):
            minimum(put(b'a', A), A)
