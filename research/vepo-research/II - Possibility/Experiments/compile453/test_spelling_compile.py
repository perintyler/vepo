from itertools import product
from random import Random
import unittest

from spelling_compile import check
from spelling_cost import Dictionary, Work, subsets
from spelling_program import Graph, compile_tables, dense, emit, pool
from spelling_roots import nonnegative, polynomial, retain


class CompilerTest(unittest.TestCase):
    def test_rank_and_suffix_pool(self):
        mask = (1 << 127) | (1 << 64) | 3
        self.assertEqual([dense(mask, i) for i in range(16)], sorted(subsets(mask)))
        words = [b"abcd", b"bcd", b"xcd", b"cd", b"a", b"a"]
        buf, offsets = pool(words)
        self.assertEqual(len(buf), 8)
        for word in words:
            start = offsets[word]
            self.assertEqual(buf[start:start+len(word)], word)

    def test_signs_and_cutoff(self):
        work = Work()
        self.assertFalse(nonnegative({0: 1}, work, [0]))
        rng = Random(453)
        for _ in range(80):
            f = {rng.randrange(64): rng.randint(-10, 10) for _ in range(12)}
            minimum = min(sum(v for m, v in f.items() if d & m == m) for d in range(64))
            self.assertEqual(nonnegative(f, work, [200]), minimum >= 0)

    def test_all_assignments(self):
        work = Work()
        rng = Random(452)
        for n in range(1, 5):
            words = list(map(bytes, product(b"ab", repeat=n)))
            for _ in range(10):
                old, new = (set(rng.sample(words, rng.randrange(min(5, len(words))+1)))
                            for _ in range(2))
                counts = {s: rng.randint(1, 9) for s in words if rng.randrange(2)}
                t = Dictionary(n, old, new, counts, work)
                positions = retain(t, work)
                polys = [polynomial(terms, work) for terms in t.roots]
                for active in subsets(t.optional):
                    costs = [sum(c for m, c in p.items() if active & m == m) for p in polys]
                    self.assertEqual(min(positions, key=costs.__getitem__), costs.index(min(costs)))
                    d = active | t.fixed
                    if d:
                        self.assertEqual(t.choose(d), (min(costs)+t.mass, costs.index(min(costs))))

    def test_reject_corrupt_tail(self):
        t = Dictionary(2, set(), {b"ab"}, {}, Work())
        graph = Graph(Work())
        q = graph.intern((b"ab", bytes([1, 1])))
        with self.assertRaises(ValueError):
            graph.verify(t, q, t.new, 0, 3)

    def test_native_ties_and_unsampled_length(self):
        work = Work()
        t = Dictionary(3, {b"aaa", b"ccc"}, {b"aab", b"ccc", b"cab"},
                       {b"aaa": 3, b"aab": 2, b"baa": 10, b"ccc": 4, b"aba": 5}, work)
        empty = Dictionary(2, set(), {b"aa", b"ba"}, {}, work)
        self.assertEqual(retain(empty, work), [0])
        tables = {2: empty, 3: t}
        for prune in (False, True):
            flags, data = compile_tables(tables, work, prune)
            self.assertEqual(set(flags), {b"aaa", b"aab", b"cab", b"aa", b"ba"})
            source, total = emit(data)
            self.assertGreater(total, 0)
            self.assertGreater(check(source, flags, tables, work, 100), 0)
        self.assertGreater(work["cases"], 1000)

