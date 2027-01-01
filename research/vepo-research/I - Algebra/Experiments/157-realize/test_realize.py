import unittest
from guards import Guard, Leaf, Original, Plan, compile_edits
from realize import possible, realize


class Image(unittest.TestCase):
    def test_obstruction_and_extension(self):
        a, b = b'd/0/x', b'd/1'
        slots = ((a, Guard.PRESENT), (b, Guard.PRESENT))
        out = ((a, Original(b)), (b, Original(a)))
        u = Plan((b'd',), slots, out)
        self.assertFalse(possible(u))
        self.assertIsNone(realize(u))
        v = Plan((b'd', b'e'), slots, out)
        self.assertEqual(compile_edits(realize(v)), v)

    def test_mixed(self):
        p = Plan((b'a', b'b'), ((b'a', Guard.PRESENT), (b'b/0', Guard.ANY)),
                 ((b'a/0', Leaf(7, b'x')), (b'b', Original(b'a'))))
        self.assertEqual(compile_edits(realize(p)), p)
        self.assertEqual(realize(Plan()), ())

    def test_invalid(self):
        for p in (Plan((b'a', b'a/b')), Plan((b'a',), ((b'b', Guard.ANY),)),
                  Plan((b'x',), ((b'x', Guard.ANY),), ((b'x', Original(b'x')),)),
                  Plan((b'x',), ((b'x', Guard.PRESENT),),
                       ((b'x/a', Original(b'x')), (b'x/b', Original(b'x'))))):
            with self.assertRaises(ValueError):
                possible(p)
