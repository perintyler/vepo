import unittest
from itertools import product

from ancestral import arcs
from modes import prepare, partition, safe
from splicing import factor
from test_splicing import build


def diamonds(bits):
    return tuple(y for i,b in enumerate(bits) for y in (3*i+b,3*i+2))


class Signals(unittest.TestCase):
    def test_three(self):
        paths = [diamonds(x) for x in product((0,1), repeat=3) if not all(x)]
        f = prepare(factor(*build(paths)))
        bundles = [set(arcs(diamonds(x))) for x in [(1,0,0),(0,1,0),(0,0,1)]]
        ans, possible, _ = partition(f, bundles)
        self.assertEqual(len(ans),2)
        self.assertEqual(possible,[True]*7+[False])

    def test_reject(self):
        f = prepare(factor(*build([(1,2)])))
        with self.assertRaises(ValueError):
            safe(f,{(-1,2)})

    def test_infeasible_bundle(self):
        f = prepare(factor(*build([diamonds(x) for x in [(1,0),(0,1)]])))
        self.assertIsNone(partition(f,[f.allowed])[0])
