import unittest
from guards import Guard, Leaf, Original, Plan, move
from eight import compile_parallel, independent


def hard(optional=True):
    roots = (b'a', b'b')
    ins, out = [], []
    for r in roots:
        for j in (b'/0/x', b'/1'):
            p = r+j
            ins.append((p, Guard.PRESENT))
            out.append((p, Original(p)))
        if optional:
            ins.extend((r+j, Guard.ANY) for j in (b'/2', b'/3'))
    return Plan(roots, tuple(ins), tuple(out))


class Eight(unittest.TestCase):
    def test_depth(self):
        self.assertEqual(compile_parallel(hard()).depth, 8)
        self.assertEqual(compile_parallel(hard(False)).depth, 7)
        self.assertEqual(compile_parallel(Plan()).depth, 0)

    def test_anchor(self):
        z = Plan((b'a', b'b'), ((b'a', Guard.ANY), (b'b', Guard.PRESENT)),
                 ((b'a', Original(b'b')), (b'b/0', Leaf(7, b'x'))))
        self.assertLessEqual(compile_parallel(z).depth, 7)

    def test_conflicts(self):
        self.assertTrue(independent([move(b'a', b'a/x'), move(b'b', b'b/x')]))
        self.assertFalse(independent([move(b'a', b'a/x'), move(b'b', b'a/y')]))

