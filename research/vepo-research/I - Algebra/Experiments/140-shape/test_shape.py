import unittest

from guards import Leaf
from shape import Probes, minimum


A = Leaf(0o100644, b'a')
B = Leaf(0o100755, b'a')


def check(probes, inputs, empty, tree):
    def count(p):
        return sum(not p or q == p or q.startswith(p+b'/') for q in tree)
    return probes.proves(inputs, empty, tree.get, count)


class Shape(unittest.TestCase):
    def test_ancestor(self):
        p = Probes((b'a/b',), ())
        self.assertFalse(check(p, {}, {b'a/b'}, {b'a': A}))
        self.assertTrue(check(p, {b'a/c': A}, {b'a/b'}, {b'a/c': A}))
        self.assertFalse(check(p, {b'a/c': A}, {b'a/b'}, {b'a/c': B}))

    def test_balance(self):
        e = {b'a', b'b', b'c'}
        p = minimum({}, e, {b'x': A})
        self.assertEqual(p.size({}), 2)
        self.assertTrue(check(p, {}, e, {b'x/y': A, b'x/z': B}))
        self.assertFalse(check(p, {}, e, {b'x/y': A, b'b/r': B}))
        self.assertFalse(check(Probes((b'', b'a/b'), ()), {}, {b'a'}, {b'a/b': A}))

    def test_virtual(self):
        p = minimum({}, {b'a/b/c', b'x/d'}, {})
        self.assertEqual(p.size({}), 1)
        self.assertTrue(check(p, {}, {b'a/b/c', b'x/d'}, {}))
        self.assertEqual(minimum({}, set(), {}).size({}), 0)

    def test_invalid(self):
        for tree in [{b'a': A}, {b'a/b/c': B}, {b'a/b': A}]:
            with self.assertRaises(ValueError):
                minimum({}, {b'a/b'}, tree)
