import unittest
from guards import Guard, Leaf, compile_edits, compose, delete, move, put
from divide import finish, prepare, rank, sandwich, section

X = Leaf(7, b'x')
Y = Leaf(8, b'y')


class Divide(unittest.TestCase):
    def test_erase(self):
        p = put(b'a', X)
        self.assertIsNone(finish(p, put(b'a', Y, Guard.PRESENT)))
        self.assertIsNone(prepare(p, put(b'a', Y)))
        self.assertIsNotNone(finish(p, put(b'a', Y)))

    def test_section(self):
        p = compile_edits([move(b'a', b'b'), delete(b'c'), put(b'd', Y)])
        q = section(p)
        self.assertEqual(compose(compose(p, q), p), p)
        self.assertEqual(compose(compose(q, p), q), q)

    def test_bypass(self):
        t = compile_edits([move(b'a', b'b'), move(b'c', b'd')])
        p = put(b'a/0', X)
        self.assertGreater(rank(t), rank(p))
        u, v = sandwich(p, t)
        self.assertEqual(compose(compose(u, p), v), t)
        self.assertIsNone(sandwich(compile_edits([put(r, X) for r in t.roots]), t))
