import unittest
from guards import Guard, Leaf, Original, Plan, compose, delete, move, put
from supports import solve


def extend(p):
    a = (b'a/x', b'a/y')
    return Plan((b'a',)+p.roots, tuple((s, Guard.PRESENT) for s in a)+p.inputs,
                tuple((s, Original(s)) for s in a)+p.outputs)


class Supports(unittest.TestCase):
    def test_forced(self):
        p = put(b'b', Leaf(7, b'x'))
        z = solve(p, extend(p))
        self.assertTrue(z.least)
        self.assertEqual(z.forced, (b'a',))
        self.assertEqual(z.repair.roots, (b'a', b'b'))

    def test_choice(self):
        p = delete(b'b')
        z = solve(p, extend(p))
        self.assertFalse(z.least)
        self.assertEqual(z.repair.roots, (b'a', b'b/0'))
        self.assertEqual(z.alternative.roots, (b'a', b'b/1'))

    def test_refinement(self):
        p = move(b'a', b'b')
        t = move(b'a', b'b', Leaf(7, b'x'))
        z = solve(p, t)
        self.assertEqual(z.repair.roots, (b'b',))
        self.assertEqual(z.repair.updates(), ())
        self.assertEqual(compose(p, z.repair), t)
        self.assertEqual(solve(p, p).repair, Plan())
