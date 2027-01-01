from itertools import product
from random import Random
from types import SimpleNamespace
import unittest

from action_code import allowed
from joint_profile import models
from legal_faces import partition, quotient, setup
from legal_policy import dispatch, Forest, Front, policies
from spelling_cost import Work, subsets


class LegalIndexTest(unittest.TestCase):
    def test_second_cycle(self):
        clauses = [(-3, -2, 1), (-3, -1, 2), (-3, 1, 2), (-2, 3), (-1, 3)]
        rep, rows = quotient({1, 2, 3}, clauses, Work())
        self.assertEqual(rep, {1: 1, 2: 1, 3: 1})
        self.assertFalse(rows)
        self.assertEqual(partition({1}, rows, Work()), [(0, 1)])

    def test_legal_faces(self):
        rng = Random(526)
        for _ in range(100):
            rows = [(-a, b) for a, b in (rng.sample(range(1, 7), 2) for _ in range(9))]
            rep, rules = quotient(set(range(1, 7)), rows, Work())
            actual = []
            for on, free in partition(set(rep.values()), rules, Work()):
                for u in subsets(free):
                    actual.append(sum(1 << (i-1) for i, j in rep.items()
                                      if (on | u) >> (j-1) & 1))
            expected = [x for x in range(64)
                        if all(not (x >> (-a-1) & 1) or (x >> (b-1) & 1) for a, b in rows)]
            self.assertEqual(sorted(actual), expected)

    def test_shared_dictionary(self):
        f = Front([(0, 1)], {1}, Work())
        rows = f.prune([(0, 3), (1, 0), (2, 0)])
        self.assertEqual(f.integrate(rows), 1)
        self.assertEqual(min(map(f.value, rows)), 2)
        with self.assertRaises(ValueError):
            setup({b"a": {0: 1, 1: -2}}, {1: 1})

    def test_shared_paths(self):
        rng = Random(524)
        w = Work()
        forest = Forest(w)
        words = list(map(bytes, product(b"ab", repeat=3)))
        for _ in range(100):
            keys = set(rng.sample(words, rng.randint(1, 7)))
            weights = {x: {0: 1, 1: rng.randint(-1, 1), 2: rng.randint(0, 2)}
                       for x in rng.sample(words, rng.randint(0, 8))}
            m, = models([], keys, weights, w)
            f, roots = policies(m, m.table.fixed, weights, [(0, 3)], forest, w)
            for root in roots.values():
                for s in map(bytes, product(b"ab\x00\xff", repeat=3)):
                    yes, count = forest.lookup(root, s)
                    self.assertEqual(yes, s in keys)
                    self.assertTrue(3 * yes <= count <= 3)

            def brute(q, k, positions):
                if not k or not positions:
                    return 0
                return sum(q.values()) + min(
                    sum(brute({s: y for s, y in q.items() if s[j] == x},
                              [s for s in k if s[j] == x], positions - {j})
                        for x in b"ab") for j in positions)

            for u in subsets(3):
                q = {x: sum(a for b, a in z.items() if not b or b & u)
                     for x, z in weights.items()}
                predicted = min(sum(a for b, a in zip(f.cols, row) if not b or b & u)
                                for row in roots)
                self.assertEqual(brute(q, keys, {0, 1, 2}), predicted)

    def test_flag_dispatch(self):
        block = [(0, 0, 2), (1, 1, 0), (2, 3, 0)]
        roots, nodes = dispatch({3: block}, Work())
        for x in range(4):
            q = roots[3]
            while q >= 0:
                j, lo, hi = nodes[q]
                q = hi if x >> j & 1 else lo
            self.assertEqual(~q, [0, 1, 0, 2][x])

    def test_hidden_coordinate(self):
        rng = Random(525)
        for _ in range(80):
            rows = [tuple(rng.randint(-2, 2) for _ in range(4)) for _ in range(3)]
            f = SimpleNamespace(cubes=[(0, 32771)], cols=[0, 1, 2, 32768])
            groups = [(SimpleNamespace(n=10), 0, f, rows)]
            planes = allowed(32771, groups, Work())[10]
            for a, b in product(range(2), repeat=2):
                x = a + 2*b
                for i, plane in enumerate(planes):
                    ok = True
                    for hidden in [0, 1]:
                        costs = [v + y*a + z*hidden + t*b for v, y, z, t in rows]
                        ok &= costs[i] == min(costs)
                    self.assertEqual(ok, bool(plane >> x & 1))
                    self.assertEqual(ok, bool(plane >> (32764+x) & 1))
