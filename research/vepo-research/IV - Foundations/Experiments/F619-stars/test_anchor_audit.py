from itertools import combinations, product
import unittest

from anchor_audit import request, verify


def ids(n):
    return tuple(f"{i:064x}" for i in range(n))


def observe(h, anchors, colors):
    return tuple(colors[int(a, 16)] ^ colors[int(b, 16)]
                 for a, b in request(h, anchors))


class AnchorTests(unittest.TestCase):
    def test_completions(self):
        # All single-bit tables on five snapshots and a noninitial anchor set.
        bound = 512*(104 + 2*24*10 + 40) + 150000
        self.assertLessEqual(2*bound, 1500000)
        h, a = ids(5), (4, 1, 2)
        edges = tuple((int(x, 16), int(y, 16)) for x, y in request(h, a))
        self.assertEqual(len(set(edges)), 9)
        self.assertEqual(set(combinations(range(5), 2)) - set(edges), {(0, 3)})
        supports = [()] + [(j,) for j in range(5)]
        for row in product(range(2), repeat=9):
            result = verify(h, a, row, labels=1, faults=1, max_work=104)
            options = []
            for last in (0, 1):
                options.append({(bad, i) for bad in supports for i in range(4)
                                if all(x in bad or y in bad or v == (x <= i < y)
                                       for (x, y), v in zip(edges+((0, 3),), row+(last,)))})
            valid = [s for s in options if s]
            expected = ("inconsistent" if not valid else
                        "complete" if valid[0] == valid[-1] else "open")
            self.assertEqual(result.status, expected)
            if expected == "open":
                w = result.witness
                self.assertEqual(w.pair, (0, 3))
                self.assertTrue(any(s == w.fixed_support for s, i in options[w.required]))
                self.assertFalse(any(s == w.fixed_support for s, i in options[1-w.required]))
                self.assertTrue(any(s == w.free_support for s, i in options[0] & options[1]))
            else:
                self.assertIsNone(result.witness)

    def test_vector_and_nonminimum(self):
        h, a = ids(7), (1, 4, 2, 3, 5)
        clean = observe(h, a, (0, 1, 1, 3, 7, 7, 7))
        self.assertEqual(verify(h, a, clean, labels=3, faults=2,
                                max_work=1000).status, "open")
        edges = request(h, a)
        # Independent inconsistencies on two disjoint comparisons force
        # every hypothesis to spend both allowances on anchor vertices.
        row = tuple(x ^ int(p in ((h[1], h[2]), (h[4], h[5])))
                    for p, x in zip(edges, clean))
        self.assertEqual(verify(h, a, row, labels=3, faults=2,
                                max_work=1000).status, "complete")
        self.assertEqual(verify(h, a, row, labels=3, faults=1,
                                max_work=1000).status, "inconsistent")

    def test_order_and_extremes(self):
        h, a = ids(5), (2,)
        for colors in ((0, 0, 1, 1, 0), (0, 1, 0, 1, 1), (0, 0, 0, 0, 0)):
            self.assertEqual(verify(h, a, observe(h, a, colors), labels=1, faults=0,
                                    max_work=21).status, "inconsistent")
        self.assertEqual(verify(h, a, observe(h, a, (0, 0, 1, 1, 1)), labels=1,
                                faults=0, max_work=21).status, "complete")

    def test_guards(self):
        for a, row, f, work in (
            ((0, 1), (0,)*7, 1, 1000), ((0, 0), (), 1, 1000), ((5,), (), 0, 1000),
            ((0,), (True,)*4, 0, 1000), ((0,), (2,)*4, 0, 1000),
            ((0,), (), 0, 1000), ((0,), (0,)*4, 0, 20), ((0,), (), -1, 1000),
        ):
            with self.assertRaises(ValueError):
                verify(ids(5), a, row, labels=1, faults=f, max_work=work)
