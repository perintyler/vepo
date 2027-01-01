"""Exhaustive oracles for the bounded historical file index."""

from itertools import combinations, product
import random
import unittest

from donor_space import Space
from map_index import Index
from order_blocks import Work


class MapTests(unittest.TestCase):
    def test_two_independent_cycles(self):
        before = {"a": b"fn f() {}\n", "b": b"fn g() {}\n", "uses": b"f(); g();"}
        after = {"c": before["a"], "d": before["b"], "uses": before["uses"]}
        s = Space([before, after])
        self.assertEqual(s.all.count, 4)
        self.assertEqual(s.batches(s.donor(0), s.donor(1)), [[0, 2], [1, 3]])
        with self.assertRaises(ValueError):
            s.check((0, 0, 1, 0, 0))
        with self.assertRaises(ValueError):
            s.check((1, 0, 0, 0, 0))

    def test_identical_aliases_and_empty(self):
        s = Space([{"p": b""}, {}, {"q": b"q"}])
        self.assertEqual(s.all.count, 2)
        self.assertEqual(s.donor(0), s.donor(1))
        self.assertEqual(s.batches((0, 0), (1, 1)), [])
        self.assertEqual(s.report({"else": b"!"})["mismatches"], 1)
        self.assertEqual(Space([{}]).report(start=0)["minimum_peak"], 0)
        for rank in (-1, 2, True):
            with self.assertRaises(ValueError):
                s.all.pick(rank)
        with self.assertRaises(ValueError):
            s.index.solve(lambda i, v: 0.1)
        with self.assertRaises(ValueError):
            s.donor(-1)
        with self.assertRaises(ValueError):
            s.check((0, 3))

    def test_exempt_and_signature(self):
        empty = {"use": b"f();"}
        new = {"use": b"f(); // changed", "def": b"fn f() {}"}
        self.assertEqual(Space([empty, new]).all.count, 3)
        old = {**empty, "def": b"fn f() { }"}
        self.assertEqual(Space([old, new]).all.count, 2)
        self.assertEqual(Space([old, old, new]).all.count, 2)
        self.assertEqual(Space([old, {"use": new["use"], "def": old["def"]}]).all.count, 2)

    def test_refusals(self):
        with self.assertRaisesRegex(ValueError, "nonbinary"):
            Space([{"use": b"f();", p: b"fn f() {}"} for p in "abc"])
        with self.assertRaisesRegex(ValueError, "aliases"):
            Index([[0, 0], [0, 1]], [((0, 1), (1, 2))], Work())
        with self.assertRaisesRegex(ValueError, "no legal"):
            Index([[0], [0]], [((0, 1), (1, 1))], Work())
        with self.assertRaises(ValueError):
            Space([])
        with self.assertRaises(OverflowError):
            Space([{str(i): b"" for i in range(161)}])

    def test_signed_random_tables(self):
        rng = random.Random(256)
        for _ in range(96):
            n, k = rng.randint(2, 5), rng.randint(2, 3)
            boxes = [((i, 1 << a), (j, 1 << b))
                     for i, j in combinations(range(n), 2)
                     for a, b in product(range(k), repeat=2)
                     if a != b and not rng.randrange(3)]
            idx = Index([range(k)] * n, boxes, Work())
            costs = [[rng.randint(-2, 2) for _ in range(k)] for _ in range(n)]
            oracle = {x: sum(costs[i][v] for i, v in enumerate(x))
                      for x in product(range(k), repeat=n)
                      if not any(all(mask >> x[i] & 1 for i, mask in box) for box in boxes)}
            optimum = idx.solve(lambda i, v: costs[i][v])
            self.assertEqual(optimum.cost, min(oracle.values()))
            winners = {x for x in oracle if oracle[x] == optimum.cost}
            self.assertEqual(optimum.count, len(winners))
            self.assertEqual({optimum.pick(i) for i in range(optimum.count)}, winners)

    def test_records_directly(self):
        rng = random.Random(257)
        for _ in range(72):
            files = []
            for j in range(2):
                rows = {str(i): b"" for i in range(4)}
                for name in (b"f", b"g", b"h"):
                    rows[str(rng.randrange(4))] += b"fn " + name + b"() {}\n"
                    rows[str(rng.randrange(4))] += name + b"();\n"
                files.append(rows)
            s = Space(files)
            accepted = set()
            for x in product(range(2), repeat=4):
                try:
                    s.check(x)
                except ValueError:
                    continue
                accepted.add(tuple(row.index(row[a]) for row, a in zip(s.versions, x)))
            self.assertEqual(s.all.count, len(accepted))
            self.assertEqual({s.all.pick(i) for i in range(s.all.count)}, accepted)
            s.batches(s.donor(0), s.donor(1))


if __name__ == "__main__":
    unittest.main()
