from dataclasses import replace
from itertools import combinations, product
import unittest

from snapshot_panel import Panel, build, diagnose


def ids(n):
    return tuple(f"{i:064x}" for i in range(n))


def crossing_size(edges, i, j):
    # On five snapshots the smaller side has at most two vertices.
    crossing = [e for e in edges if sum(i < v <= j for v in e) == 1]
    if any(set(x).isdisjoint(y) for x, y in combinations(crossing, 2)):
        return 2
    return int(bool(crossing))


class SnapshotTests(unittest.TestCase):
    def test_optimal(self):
        # Every graph up through three edges, then every demand vector.
        bound = 176*6*20 + 216*(864+176*6+6*20) + 180000
        self.assertLessEqual(2 * bound, 1500000)
        h = ids(5)
        pairs = tuple(combinations(range(4), 2))
        caps = tuple(min(j-i, 5-j+i) for i, j in pairs)
        table = [(k, tuple(crossing_size(edges, *p) for p in pairs))
                 for k in range(4)
                 for edges in combinations(combinations(range(5), 2), k)]
        for vector in product(*(range(c+1) for c in caps)):
            demands = tuple((i, j, d) for (i, j), d in zip(pairs, vector) if d)
            panel = build(h, demands, max_work=864)
            self.assertEqual(panel.request, tuple((h[a], h[b]) for a, b in panel.edges))
            for i, j, d in demands:
                self.assertGreaterEqual(crossing_size(panel.edges, i, j), d)
            optimum = next(k for k, scores in table if
                           all(x >= y for x, y in zip(scores, vector)))
            self.assertEqual(len(panel.edges), optimum)

    def test_all_answers(self):
        demands = tuple((i, j, min(j-i, 7-j+i)) for i, j in combinations(range(6), 2))
        p = build(ids(7), demands, max_work=3000)
        self.assertEqual(len(p.edges), 5)
        self.assertLess(len({x for e in p.edges for x in e}), 2*len(p.edges))
        for erased in ((), (2,), (0, 4)):
            choices = [(None,) if set(edge).intersection(erased) else (True, False)
                       for edge in p.edges]
            for flags in product(*choices):
                for f in range(2):
                    possible = diagnose(p, flags, faults=f, erased=erased, max_work=36)
                    def consistent(i, bad):
                        return all(v is None or a in bad or z in bad or v == (a <= i < z)
                                   for (a, z), v in zip(p.edges, flags))
                    expected = tuple(i for i in range(6) if any(
                        consistent(i, bad) for bad in combinations(range(7), f)))
                    self.assertEqual(possible, expected)
                    self.assertTrue(all(j-i < 2*f+len(erased)+1
                                        for i, j in combinations(possible, 2)
                                        if 7-j+i >= 2*f+len(erased)+1))

    def test_shared_endpoint(self):
        p = Panel(ids(4), ((0, 1), (1, 2), (2, 3)), 0)
        self.assertIn(2, diagnose(p, (True, True, True), faults=1, max_work=12))
        self.assertEqual(diagnose(p, (True, True, True), faults=0, max_work=12), ())
        p = build(ids(4), (), max_work=250)
        self.assertEqual(diagnose(p, (), faults=0, max_work=3), (0, 1, 2))

    def test_guards(self):
        for bad in (((0, 1, 2),), ((0, 3, 1),), ((0, 1, True),), ((2, 1, 1),)):
            with self.assertRaises(ValueError):
                build(ids(4), bad, max_work=1000)
        with self.assertRaises(ValueError):
            build(ids(4), (), max_work=249)
        p = build(ids(4), ((0, 1, 1),), max_work=300)
        for flags, erased in (((1,), ()), ((None,), ()), ((True,), (1,)), ((), ())):
            with self.assertRaises(ValueError):
                diagnose(p, flags, faults=0, erased=erased, max_work=50)
        with self.assertRaises(ValueError):
            diagnose(p, (False,), faults=0, max_work=5)
        for edges in (((0, 1), (0, 2), (1, 2)), ((0, 1), (0, 2), (0, 3))):
            with self.assertRaises(ValueError):
                diagnose(replace(p, edges=edges), (False,)*3, faults=0, max_work=50)
