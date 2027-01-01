import unittest

from writer import strongest, abstract, graph, assign, verify
from routecover import covers
from synclabel import forbidden, color


class Directed(unittest.TestCase):
    def test_complete(self):
        n = 6
        masks = {}
        for i in range(n):
            masks[i-1, i] = sum(1 << (n*i+j) for j in range(n))
            masks[n+i-1, n+i] = sum(1 << (n*j+i) for j in range(n))
        ps = [(i-1,) for i in range(2*n)]
        pairs = sorted(covers(ps, masks)[0])
        bad = forbidden(ps, masks)[0]
        colors = color(graph(pairs, bad))[1]
        self.assertEqual((len(pairs), len(set(colors))), (36, 1))
        self.assertTrue(verify(pairs, bad, *assign(masks, pairs, colors)))

    def test_diamonds(self):
        ps, m = [], {}
        v = -1
        for n in range(1, 11):
            ps.extend([(v,), (v,), (v+1, v+2)])
            for k in (1, 2):
                m[v, v+k] = m[v+k, v+3] = k
            v += 3
            result = abstract(ps, dict.fromkeys(m, 1), *strongest(ps, m))
            self.assertEqual(result[1], 2)

    def test_write_max(self):
        ps = [(-1,), (0,), (1,)]
        w = {(-1, 0): 9, (0, 1): 1, (1, 2): 3}
        self.assertEqual(abstract(ps, w, dict.fromkeys(w, 1), dict(zip(w, (0, 0, 1))))[1], 12)
