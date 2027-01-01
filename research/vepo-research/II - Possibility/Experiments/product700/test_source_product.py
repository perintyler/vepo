"""Small exhaustive tests for symbolic lifts and the quotient by translated prices."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from order_blocks import Work
from price_atlas import PriceAtlas, normalize, select_bit
from product_proof import subsets, term, universal
from repair_product import choose, pareto
from repair_rules import holds, toggle


class TestProduct(unittest.TestCase):
    def test_shared_toggle(self):
        model = {1: True, 2: False, 3: True}
        copies = {1: 1, 2: 1, 3: 3}
        for row in product([1, 2, -1, -2, 3, -3, TRUE, -TRUE], repeat=2):
            required = term(model, copies, row)
            for active in subsets([1, 3]):
                x = toggle(model, {i for i, k in copies.items() if k in active})
                actual = all(holds(x, i) for i in row)
                expect = required is not None and all((abs(t) in active) == (t > 0) for t in required)
                self.assertEqual(actual, expect)
        universal(model, copies, [(1, 2)], Work())
        with self.assertRaises(ValueError):
            universal(model, copies, [(1, 3)], Work())

    def test_ties(self):
        values = {((1, 3, 1), 1): 1, ((1, 3, 1), 2): 2, ((2, 3, 1), 3): 3,
                  ((2, 1, 1), 4): 4}
        self.assertEqual(set(pareto(values).values()), {1, 2, 4})

    def test_translate(self):
        a = {(1, 5, 2), (2, 4, 2)}
        b = {(1, 6, 2), (2, 5, 2)}
        self.assertEqual(normalize(a)[0], normalize(b)[0])
        atlas = PriceAtlas([], [[(v, i) for i, v in enumerate(sorted(g))] for g in (a, b)])
        self.assertEqual(atlas.count, 2)
        self.assertEqual(atlas.select(atlas.rank(a)), (a, 0))
        self.assertEqual(atlas.select(atlas.rank(b)), (b, 1))
        with self.assertRaises(ValueError):
            atlas.rank({(1, 4, 2), (2, 3, 2)})

    def test_price_index(self):
        rng = Random(700)
        families = [[((1, 7, 1), 0), ((2, 6, 2), 1)], [((1, 8, 1), 2), ((2, 7, 2), 3)],
                    [((1, 3, 2), 4), ((1, 3, 2), 5)]]
        for n in range(9):
            items = [(rng.randrange(3), (), rng.randrange(1, 6)) for i in range(n)]
            atlas = PriceAtlas(items, families)
            by_rank = []
            for bits in range(1 << n):
                group = choose(bits, range(n))
                files = len({items[i][0] for i in group})
                size = sum(items[i][2] for i in group)
                for family in families:
                    by_rank.append(frozenset((a+files, b+size, c+len(group)) for (a, b, c), _ in family))
            self.assertEqual(atlas.count, len(set(by_rank)))
            for k in range(atlas.count):
                costs, rank = atlas.select(k)
                self.assertEqual(by_rank[rank], costs)
                self.assertEqual(atlas.rank(costs), k)
            for bad in [-1, atlas.count, True]:
                with self.assertRaises(ValueError):
                    atlas.select(bad)

    def test_bits(self):
        for k, pos in enumerate([0, 9, 178, 300]):
            self.assertEqual(select_bit(1 + (1 << 9) + (1 << 178) + (1 << 300), k), pos)
        with self.assertRaises(ValueError):
            select_bit(1, 1)
        with self.assertRaises(ValueError):
            choose(4, [10, 11])

    def test_limits(self):
        with self.assertRaises(OverflowError):
            PriceAtlas([("path", (), 3)]*15, [[((0, 0, 0), 0)]])
        with self.assertRaises(OverflowError):
            PriceAtlas([("path", (), 100000001)], [[((0, 0, 0), 0)]])
