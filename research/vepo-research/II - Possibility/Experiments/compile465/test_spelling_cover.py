from itertools import product
from random import Random
import unittest

from spelling_compile import check
from spelling_cost import Dictionary, Work, subsets
from spelling_cover import entry_count, hit, minimum_entries, witness
from spelling_program import compile_tables, emit


class CoverTest(unittest.TestCase):
    def test_dominance_changes_after_a_witness(self):
        weights = {1: 1, 2: 2, 4: 3}
        self.assertEqual(hit([3], weights, Work()), 1)
        self.assertEqual(hit([3, 6], weights, Work()), 2)
        self.assertEqual(hit([3, 5], dict.fromkeys(weights, 1), Work()), 1)

    def test_strict_witness(self):
        self.assertEqual(witness([{1: 1}, {0: 1, 2: -1}], 3, 0, Work()), 1)
        self.assertIsNone(witness([{1: 1}, {0: 1, 1: -1}], 1, 0, Work()))
        with self.assertRaises(OverflowError):
            witness([{0: 1}], 0, 0, Work(separation_states=200_000))

    def test_all_menus(self):
        work = Work()
        rng = Random(464)
        for n in range(1, 8):
            words = list(map(bytes, product(b"ab", repeat=n)))
            for _ in range(20):
                old, new = (set(rng.sample(words, rng.randint(0, min(len(words), 4))))
                            for _ in range(2))
                c = {w: rng.randint(1, 10) for w in words if rng.randrange(2)}
                t = Dictionary(n, old, new, c, work)
                chosen = minimum_entries(t, work)
                possible = set(range(1 << n))
                for flags in subsets(t.optional):
                    if not (flags | t.fixed):
                        continue
                    costs = [sum(tab[flags & m] for m, tab in row) for row in t.roots]
                    opt = min(costs)
                    self.assertEqual(min(costs[i] for i in chosen), opt)
                    winners = sum(1 << i for i, cost in enumerate(costs) if cost == opt)
                    possible = {x for x in possible if x & winners}
                sizes = [entry_count(t, i) for i in range(n)]
                expected = min((sum(sizes[i] for i in range(n) if x >> i & 1), x.bit_count())
                               for x in possible)
                self.assertEqual((sum(sizes[i] for i in chosen), len(chosen)), expected)

    def test_accept_alternative_tie_reject_suboptimal(self):
        work = Work()
        for counts in ({}, {b"ba": 1}):
            t = Dictionary(2, set(), {b"aa", b"ab", b"ac"}, counts, work)
            self.assertEqual([entry_count(t, i) for i in range(2)], [8, 6])
            self.assertEqual(t.choose(t.new)[1], 0)
            self.assertEqual(minimum_entries(t, work), [0] if counts else [1])
            tables, menus = {2: t}, {2: [1]}
            flags, arrays = compile_tables(tables, work, menus=menus)
            source, _ = emit(arrays)
            if counts:
                with self.assertRaises(ValueError):
                    check(source, flags, tables, work, 10, menus=menus)
            else:
                self.assertGreater(check(source, flags, tables, work, 10, menus=menus), 0)
