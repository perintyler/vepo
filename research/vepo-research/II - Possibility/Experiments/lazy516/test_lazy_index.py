from random import Random
import unittest

from file_index import compile_index
from lazy_index import compile_lazy, dependencies, translate, verify, winner
from spelling_cost import Work, bits
from spelling_files import family


class LazyIndexTest(unittest.TestCase):
    def test_projection_and_ties(self):
        rng = Random(516)
        for _ in range(150):
            scores = {j: {rng.randrange(32): rng.randrange(-4, 5) for _ in range(6)}
                      for j in [1, 2, 5]}
            hits = dependencies(scores, 31, Work())
            reduced = translate(scores, sum(hits))
            active = sum(b for b in bits(31) if any(winner(scores, x) != winner(scores, x ^ b)
                                                     for x in range(32)))
            self.assertEqual(sum(hits), active)
            for x in range(32):
                values = [sum(row.get(i, 0) for m, row in reduced.items() if m & x == m)
                          for i in range(3)]
                self.assertEqual(sorted(scores)[values.index(min(values))], winner(scores, x))

    def test_recentering(self):
        self.assertEqual(translate({0: {0: 127, 1: -127}, 1: {1: 127}}, 1)[1][1], 254)
        with self.assertRaises(ValueError):
            translate({0: {1: 1 << 30}, 1: {1: -(1 << 30)}}, 1)

    def test_cache_and_empty_lengths(self):
        for pairs, stable, profile in [
            ([(set(), set())], {b"ab"}, {}),
            ([({b"aaa"}, {b"abb"}), ({b"aaa", b"aab"}, {b"aba"})], set(),
             {3: {b"aab": 4, b"aaa": 1, b"abb": 11, b"abc": 2, b"aca": 9}}),
            ([(set(), {b"aa"}), (set(), {b"ab"})], set(), {2: {b"ac": 2, b"ba": 3}}),
        ]:
            tables, models, menus = family(pairs, stable, profile, Work())
            old, _, arrays, _, _ = compile_index(tables, models, menus, len(pairs), 0, Work())
            src, _, proofs = compile_lazy(len(pairs), tables, models, menus, arrays, Work())
            _, logs = verify(src, old, proofs, tables, pairs, stable, 8)
            self.assertGreater(logs["membership"]["cases"], 0)


if __name__ == "__main__":
    unittest.main()
