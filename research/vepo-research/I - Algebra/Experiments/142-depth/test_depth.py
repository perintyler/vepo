import unittest

from depth import compile_forest, price
from test_shape import A, B


def check(plan, tree):
    work = []
    def leaf(p):
        work.append(p)
        return tree.get(p)
    def count(p):
        work.append(p)
        return sum(p == q or q.startswith(p+b'/') for q in tree)
    ok = plan.accepts(leaf, count)
    assert len(work) <= plan.upper
    return ok, len(work)


class Depth(unittest.TestCase):
    def test_chain(self):
        p = compile_forest({}, {b'a/b/c/d'})
        self.assertEqual((p.lower, p.upper), (3, 3))
        self.assertFalse(check(p, {b'a': A})[0])
        self.assertTrue(check(p, {b'a/z': A})[0])
        self.assertFalse(check(p, {b'a/b/c/d/y': B})[0])

    def test_split(self):
        f = compile_forest({}, {b'x/y/a', b'x/y/b'})
        self.assertEqual(f.lower, 2)
        self.assertFalse(check(f, {b'x/y': B})[0])
        self.assertTrue(check(f, {b'x/y/z': B})[0])
        self.assertFalse(check(f, {b'x/y/b/c': B})[0])

    def test_witness(self):
        f = compile_forest({b'x/y': A}, {b'x/z'})
        self.assertEqual((f.lower, f.upper), (2, 2))
        self.assertFalse(check(f, {b'x/y': B})[0])
        self.assertTrue(check(f, {b'x/y': A})[0])
        self.assertEqual(price(20), 6)

    def test_partition(self):
        from depth import partition
        f = compile_forest({}, {b'x/y/a', b'x/y/b'})
        self.assertEqual(sorted(partition(f)), [(b'x', b'x/y', b'x/y/a'), (b'x/y/b',)])
