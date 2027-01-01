"""Independent path checks, short-certificate attacks and subset oracles."""

from copy import deepcopy
from random import Random
from types import SimpleNamespace
import unittest

from guarded_reach import Diagram, labels
from migration_check import verify
from migration_order import Budget, Scheduler
from products import bits
from route_bounds import direct


class MigrationTests(unittest.TestCase):
    def test_empty(self):
        w = Budget()
        p = Scheduler([], [0], [0], w).solve()
        self.assertEqual(verify([], [0], [0], p, w.charge), 0)
        self.assertEqual(p["upper"], 0)

    def test_adaptive_asymmetry(self):
        w = Budget()
        s = Scheduler(["a", "b"], [3], [1], w)
        self.assertEqual([s.cost(x) for x in range(4)], [0, 0, 1, 0])
        self.assertEqual(s.solve()["order"], ["a", "b"])

    def test_pair_integrity(self):
        paths = ["a", "b", "x"]
        # a -> x -> b with a repeated second arc, plus b -> a.
        old = [1, 4, 4, 2]
        new = [5, 6, 6, 3]
        p = dict(order=paths, misses=[0, 1, 1, 0], lower=1, upper=1,
                 core=3, pairs={"2": [[0, 1]]})
        w = Budget()
        verify(paths, old, new, p, w.charge)
        for pairs in ([], [[0, 1], [0, 2]], [[0, 0]], [[0, -1]], [[0, 3]], [[1, 0]]):
            with self.assertRaises(ValueError):
                verify(paths, old, new, dict(p, pairs={"2": pairs}), w.charge)
        # Flipping the order makes b the first choice. Both b-last and
        # a-last cases must be checked regardless of the reported order.
        with self.assertRaises(ValueError):
            verify(paths, old, new, dict(p, core=0), w.charge)

    def test_tampered(self):
        paths = ["a", "b"]
        w = Budget()
        p = Scheduler(paths, [3], [3], w).solve()
        for key, new in [("order", ["a", "a"]), ("order", ["b"]), ("upper", 0),
                         ("lower", 2), ("core", 8), ("misses", [0, 0, 0])]:
            q = deepcopy(p)
            q[key] = new
            with self.assertRaises(ValueError):
                verify(paths, [3], [3], q, w.charge)
        with self.assertRaises(ValueError):
            Scheduler(paths, [1], [2], w)

    def test_gap(self):
        # Four undirected path vertices. The chosen intersection is empty.
        p = Scheduler(list("abcd"), [3, 6, 12], [3, 6, 12], Budget()).solve()
        self.assertEqual((p["lower"], p["upper"]), (0, 1))

    def test_subset_oracle(self):
        rng = Random(11701)
        for n in range(2, 9):
            paths = list(range(n))
            for _ in range(12):
                local = [rng.randrange(1 << n) for _ in range(6)]
                graph = []
                for m in local:
                    guards = [0] + [i*s for i in labels(m) for s in (-1, 1)]
                    graph.append([(rng.randrange(6), rng.choice(guards)) for _ in range(2)])
                t = SimpleNamespace(d=Diagram(n))
                actual = [direct(t, graph, local, x) for x in range(1 << n)]
                a, b = actual[0], actual[-1]
                opt = [0]*(1 << n)
                w = Budget()
                s = Scheduler(paths, a, b, w)
                for x in range(1, 1 << n):
                    cost = sum(bool(v & x and v & ~x) for v in actual[x])
                    self.assertEqual(s.cost(x), cost)
                    opt[x] = max(cost, min(opt[x ^ j] for j in bits(x)))
                p = s.solve()
                verify(paths, a, b, p, w.charge)
                self.assertLessEqual(p["lower"], opt[-1])
                self.assertLessEqual(opt[-1], p["upper"])
