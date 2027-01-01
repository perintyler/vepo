import unittest

from bypass import Example
from pullback import floors
from writer import abstract, strongest


def escape(high):
    g = Example()
    a = g.block(-1, 1, high, 'A')
    hub = g.vertex()
    g.finish(a, hub)
    h = g.block(-1, 4, high, 'H')
    v = g.vertex()
    g.finish(h, v)
    g.edge(hub, v, 0, 0)
    d = g.block(v, 3, 1, 'D')
    jump = g.block(hub, 4, high, 'J')
    join = g.vertex()
    g.finish(d, join)
    g.finish(jump, join)
    b = g.block(join, 6, 1, 'B')
    g.finish(b, g.vertex())
    return g, (join, b)


class Demand(unittest.TestCase):
    def test_escape(self):
        g, e = escape(9)
        self.assertEqual(g.check_snapshots(), 0)
        ps, m, w = g.parents, g.masks, g.weights
        self.assertEqual(abstract(ps,w,*strongest(ps,m))[0][e], 2)
        self.assertEqual(floors(ps,m,w)[0][e], 18)

    def test_empty(self):
        self.assertEqual(floors([], {}, {}), ({}, 0, (0,0)))
        with self.assertRaises(ValueError):
            floors([()], {}, {})

    def test_cap(self):
        g, _ = escape(1)
        with self.assertRaises(OverflowError):
            floors(g.parents,g.masks,g.weights,limit=0)
