import itertools
import random
import unittest
from collections import Counter

from catalog import Catalog, _rectangles
from products import _volume


class CatalogTests(unittest.TestCase):
    def test_independent_maxima(self):
        catalog = Catalog({}, {"a": b"a", "b": b"b"}, {}, {"a": [0, 1], "b": [1, 0]})
        front = catalog.solve()
        self.assertEqual([front.best(i).volume for i in range(3)], [1, 2, 4])
        self.assertEqual(front.best(None).volume, 4)
        menu = front.best(2)
        self.assertEqual([menu.decode(i) for i in range(4)], list(range(4)))
        self.assertEqual([menu.encode(i) for i in range(4)], list(range(4)))
        for x in (-1, 4, True):
            with self.assertRaises(IndexError):
                menu.decode(x)
            with self.assertRaises(ValueError):
                menu.encode(x)
        with self.assertRaises(ValueError):
            front.best(33)

    def test_cross_file_rule_and_conditioning(self):
        new = {"a": b"foo();\n", "b": b"fn foo() {}\n"}
        catalog = Catalog({}, new, {}, {"a": [0, 1], "b": [0, 1]})
        self.assertEqual(catalog.solve().best(None).volume, 2)
        self.assertIsNone(catalog.solve(on=1, off=2).best())
        both = catalog.solve(on=1).best()
        self.assertEqual((both.decode(0), both.worst), (3, 2))
        with self.assertRaises(ValueError):
            both.encode(2)
        with self.assertRaises(ValueError):
            catalog.solve(on=1, off=1)
        with self.assertRaises(ValueError):
            catalog.solve(on=4)

    def test_same_path_intersection(self):
        clauses = [(1, -2), (-1, 1)]
        self.assertEqual(_rectangles(clauses, {1: 0, 2: 0}, [(0, 1, 2, 3)]),
                         (((0, 4),),))
        cat = Catalog({"p": b"old\nz\nx"}, {"p": b"new\nz\ny"}, {},
                      {"p": [1, 2, 1]})
        self.assertEqual(cat.solve().best().volume, 2)
        self.assertEqual(cat.family.materialize(cat.solve(on=1).best().decode(0)),
                         {"p": b"new\nz\nx"})

    def test_fingerprint_and_coverage(self):
        args = ({}, {"p": b"abc"}, {})
        cat = Catalog(*args, {"p": [0, 1]})
        again = Catalog(*args, {"p": [1, 0, 1]}, expected=cat.identity)
        self.assertEqual(again.solve().best().identity, cat.solve().best().identity)
        with self.assertRaises(ValueError):
            Catalog({}, {"p": b"xyz"}, {}, {"p": [0, 1]}, expected=cat.identity)
        with self.assertRaises(ValueError):
            Catalog(*args, {"p": [0]}, expected=cat.identity)
        for offers in ({}, {"p": [2]}, {"p": [-1]}, {"p": []}, {"p": [0], "q": [0]}):
            with self.assertRaises(ValueError):
                Catalog(*args, offers)

    def test_empty_product(self):
        cat = Catalog({"x": b"1"}, {"x": b"1"}, {"y": b"1\n2"}, {})
        p = cat.solve().best()
        self.assertEqual((p.worst, p.volume, p.decode(0), p.encode(0)), (3, 1, 0, 0))

    def test_random_submenus(self):
        rng = random.Random(5601)
        checks = probes = 0
        for i in range(100):
            n = 2 + i % 3
            costs = [[rng.randrange(-60, 61) for _ in range(rng.randrange(1, 4))]
                     for _ in range(n)]
            domains = tuple(rng.randint(1, (1 << len(row)) - 1) for row in costs)
            boxes = [tuple((p, rng.randint(1, (1 << len(costs[p])) - 1))
                           for p in rng.sample(range(n), rng.randint(1, min(n, 3))))
                     for _ in range(rng.randrange(8))]
            front = _volume(domains, boxes, costs, Counter())
            actual = Counter()
            choices = [[x for x in range(1, m + 1) if not x & ~m] for m in domains]
            for menus in itertools.product(*choices):
                checks += 1
                indices = [[j for j in range(len(row)) if m >> j & 1]
                           for row, m in zip(costs, menus)]
                values = []
                for x in itertools.product(*indices):
                    probes += 1
                    if any(all(s >> x[p] & 1 for p, s in b) for b in boxes):
                        break
                    values.append(sum(row[j] for row, j in zip(costs, x)))
                else:
                    actual[max(values)] = max(actual[max(values)], len(values))
            self.assertEqual(bool(front), bool(actual))
            if actual:
                self.assertEqual(front[-1][1], max(actual.values()))
                for limit in range(min(actual), min(actual) + 33):
                    self.assertEqual(max(z for c, z, _ in front if c <= limit),
                                     max(z for c, z in actual.items() if c <= limit))
        self.assertLess(checks, 200000)
        self.assertLess(probes, 1000000)


if __name__ == "__main__":
    unittest.main()
