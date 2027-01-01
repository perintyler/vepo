import itertools
import random
import unittest
from unittest.mock import patch

from order_blocks import Work
from ordinal_diagram import address, compile_index
from ordinal_rules import collide, parity_nullity
from source_ordinal import Atlas, injective, partition, quotient


class TestSourceOrdinal(unittest.TestCase):
    def test_independent_order(self):
        rng = random.Random(329)
        for n in range(3, 9):
            ids = set(range(1, n + 1))
            for length in range(14):
                clauses = []
                for _ in range(length):
                    row = rng.sample(sorted(ids), rng.randint(1, n))
                    clauses.append(tuple(i * rng.choice((-1, 1)) for i in row))
                order = rng.sample(sorted(ids), n)
                w = Work()
                index = compile_index(ids, clauses, order, w)
                good = []
                for x in itertools.product([False, True], repeat=n):
                    m = dict(zip(reversed(order), x))
                    if all(any(m[abs(i)] == (i > 0) for i in c) for c in clauses):
                        good.append(m)
                self.assertEqual(index[0], len(good))
                for k, model in enumerate(good):
                    self.assertEqual(address(index, k, w), model)
                    self.assertEqual(address(index, None, w, model), k)
                for bad in (-1, True, len(good)):
                    with self.assertRaises(ValueError):
                        address(index, bad, w)

    def test_injectivity(self):
        w = Work()
        a = b"a\n"
        repeat = [(1, a), (-2, a)]
        self.assertIsNotNone(collide(repeat, w))
        separated = [(1, a), (0, b"b\n"), (-2, a)]
        self.assertEqual(parity_nullity(separated, w), 1)
        injective([separated], 2, w)
        for stream in (repeat, [(1, a), (2, b"")], [(1, a), (1, b"b\n")]):
            with self.assertRaises(ValueError):
                injective([stream], 2, w)

    def test_offsets_and_quotient(self):
        atlas = Atlas.__new__(Atlas)
        atlas.work, atlas.query, atlas.build = Work(), Work(), Work()
        atlas.active = atlas.index = None
        atlas.ids = {1, 2, 3, 4}
        atlas.clauses = [(-1, 2), (-2, 1), (-2, 3)]
        atlas.rep, reduced = quotient(atlas.ids, atlas.clauses, atlas.work)
        self.assertEqual(atlas.rep[2], 1)
        with patch("source_ordinal.TREE", {(): 1}):
            atlas.leaves = list(partition(set(atlas.rep.values()), reduced, atlas.work))
        atlas.sizes = (2, 4)
        atlas.total = 6
        seen = set()
        for k in range(atlas.total):
            m = atlas.select(k)
            self.assertEqual(m[1], k < 2)
            self.assertEqual(atlas.rank(m), k)
            seen.add(tuple(sorted(m.items())))
        self.assertEqual(len(seen), 6)
        for k in (-1, True, 6):
            with self.assertRaises(ValueError):
                atlas.select(k)
        bad = atlas.select(0)
        bad[2] = False
        with self.assertRaises(ValueError):
            atlas.rank(bad)
        atlas.sizes = (3, 3)
        with self.assertRaises(ValueError):
            atlas.select(0)


if __name__ == "__main__":
    unittest.main()
