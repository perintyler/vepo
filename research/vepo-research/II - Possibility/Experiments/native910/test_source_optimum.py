"""Exhaustive differential tests of signed optimum selection."""

from collections import Counter, defaultdict
from itertools import product
from random import Random
from unittest import TestCase

from effect_spectrum import Budget
from repair_rules import valid, labels
from route_address import pins
from route_priced import Dual
from route_winners import Table, choose, select_winner


class TestWinners(TestCase):
    def test_duplicates(self):
        # Two interchangeable copies of 'x' have different occurrence identities.
        start, end = {1: False, 2: False}, {1: True, 2: True}
        chunks = [("file", (i, i), 1) for i in start]
        index = Dual(start, end, set(), chunks, 1, 1, {})
        table = Table(index, chunks, [1, 1], set(), Budget())
        self.assertEqual(table.result[:2], (1, 2))
        masks = [choose(index, table, rank, {}) for rank in range(2)]
        self.assertEqual(set(masks), {frozenset([0]), frozenset([1])})
        self.assertEqual({b"x" * len(mask) for mask in masks}, {b"x"})
        self.assertEqual({len(mask ^ {0}) for mask in masks}, {0, 2})
        self.assertEqual(Table(index, chunks, [1, 1], {0}, Budget()).result[:2], (0, 1))
        for invalid in (-1, True, 2):
            with self.assertRaises(ValueError):
                choose(index, table, invalid, {})

    def test_band_and_refusal(self):
        start, end = {1: False, 2: False}, {1: True, 2: True}
        rows = {(-1, 2), (1, -2)}
        with self.assertRaisesRegex(OverflowError, "weighted hidden class"):
            Dual(start, end, rows, [], 1, 1, {})
        chunks = [("file", (1, 1), 9)]
        out = {}
        self.assertIsNone(select_winner(start, end, rows, chunks, 1, 1, 0, out, "size"))
        self.assertEqual(out["optima"], 0)
        out = {}
        self.assertTrue(select_winner(start, end, set(), [], 1, 2, None, out, "changed"))
        self.assertEqual((out["optima"], out["price"]), (1, 0))

    def test_occurrences(self):
        start, end = {1: False, 2: True}, {1: True, 2: False}
        chunks = [("file", (1, 1), 9), ("file", (2, 2), 3)]
        for tag, price, count in [("changed", 3, 1), ("size", 0, 1), ("occurrences", 1, 2)]:
            out = {}
            select_winner(start, end, set(), chunks, 1, 1, None, out, tag)
            self.assertEqual((out["price"], out["optima"]), (price, count))

    def test_guards(self):
        start, end = {1: False}, {1: True}
        chunks = [("file", (1, 1), 9)]
        index = Dual(start, end, set(), chunks, 0, 1, {})
        for prices, origin in [([True], set()), ([0], {-1}), ([], set()), ([2**1024], set())]:
            with self.assertRaises(ValueError):
                Table(index, chunks, prices, origin, Budget())
        table = Table(index, chunks, [0], set(), Budget())
        with self.assertRaises(OverflowError):
            table.pad(0, 8193)

    def test_signed_exhaustive(self):
        rng = Random(897)
        count = reject = hits = ranks = 0
        for _ in range(180):
            V = list(range(1, 7))
            a = dict.fromkeys(V, False)
            b = {i: rng.choice([True, True, False]) for i in V}

            def term(n):
                return tuple((rng.choice([-1, 1]) * rng.choice(V) for _ in range(n)))
            rows = {q for q in (term(3) for _ in range(13)) if valid(a, [q]) and valid(b, [q])}
            rows.update(pins(a) & pins(b))
            chunks = [(0, term(2), 1) for _ in range(rng.randrange(10))]
            obs = {j: q for j, (_, q, _) in enumerate(chunks)}
            D = sum(b.values())
            L = rng.randrange(D + 1)
            H = rng.randrange(L, D + 1)
            try:
                index = Dual(a, b, rows, chunks, L, H, {})
            except OverflowError as exc:
                self.assertTrue(str(exc) in ["hidden cycle", "hidden width", "weighted hidden class"])
                reject += 1
                continue
            oracle = defaultdict(set)
            for vals in product([False, True], repeat=len(V)):
                y = dict(zip(V, vals))
                if valid(y, rows):
                    oracle[frozenset(labels(y, obs))].add(sum(vals))
            valid_set = {q for q, degrees in oracle.items() if any((L <= v <= H for v in degrees))}
            signed = [rng.randrange(-2, 3) for _ in chunks]
            donor = set(rng.sample(range(len(chunks)), len(chunks) // 2))
            for prices, origin in [([0] * len(chunks), set()), (signed, donor)]:
                table = Table(index, chunks, prices, origin, Budget())
                if valid_set:
                    scores = Counter((sum((prices[j] for j in q ^ origin)) for q in valid_set))
                    self.assertTrue(table.result[:2] == (min(scores), scores[min(scores)]))
                    hits += 1
                    expected = {q for q in valid_set if sum((prices[j] for j in q ^ origin)) == min(scores)}
                    for rank in range(table.result[1]):
                        out = {}
                        q = choose(index, table, rank, out)
                        expected.remove(q)
                        self.assertTrue((out["lo"], out["hi"]) == (min(oracle[q]), max(oracle[q])))
                        ranks += 1
                    self.assertTrue(not expected)
                else:
                    self.assertIsNone(table.result)
            count += 1
        self.assertEqual((count, reject, hits, ranks), (117, 63, 234, 389))
