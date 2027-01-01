"""Brute-force prefix sums, independent proof replay, and corruption tests."""

from collections import Counter
from itertools import permutations
from random import Random
import unittest
from unittest.mock import patch

from migration_order import Scheduler, Budget
from order_blocks import Costs, Tables, Work, certify
from order_total import Proof, solve
from products import bits


def brute(paths, old, new):
    best = None
    for order in permutations(range(len(paths))):
        x = peak = total = 0
        for i in order:
            x |= 1 << i
            misses = sum(bool(x & a and b & ~x) for a, b in zip(old, new))
            peak = max(peak, misses)
            total += misses
        if best is None or (peak, total) < best:
            best = peak, total
    return best


class TotalTests(unittest.TestCase):
    def test_empty(self):
        p = Scheduler([], [0], [0], Budget()).solve()
        r = solve([], [0], [0], p)
        self.assertEqual((r["total"], r["blocks"]), (0, []))

    def test_terms_on_full_domain(self):
        # Sol's endpoint correction examples. Full old activation enters
        # every nonempty prefix while the full new reward enters only once.
        good = Costs(Counter({2: 2, 3: 1}), Counter({3: 1}), Work())
        self.assertEqual(Proof(None).segment(good, 0, 3, 1), (3, [1, 2]))
        bad = Costs(Counter({3: 2}), Counter({3: 1}), Work())
        with self.assertRaises(ValueError):
            Proof(None).segment(bad, 0, 3, 1)

    def test_false_chords_and_unordered_slopes(self):
        costs = Costs({1: 1, 2: 3}, {}, Work())
        check = lambda blocks: certify(Tables(), costs, 3, blocks, 0, 0, None)
        self.assertEqual(check([1, 2]), (5, [1, 2]))
        for blocks in ([3], [2, 1], [1], [1, 1, 2], [0, 3], [1, -2], [True, 2]):
            with self.assertRaises(ValueError):
                check(blocks)

    def test_proof_replay(self):
        paths = list("abx")
        a, b = [1, 4, 4, 2], [5, 6, 6, 3]
        p = dict(order=paths, misses=[0, 1, 1, 0], lower=1, upper=1,
                 core=3, pairs={"2": [[0, 1]]})
        r = solve(paths, a, b, p)
        rows = r["blocks"]
        self.assertTrue(rows)
        with patch("order_total.discover", side_effect=AssertionError):
            out = solve(paths, a, b, r["plan"], rows)
            self.assertEqual(out["total"], 2)
            for corrupt in (rows[:-1], rows+[[]], [[]]+rows[1:], [[-1]]+rows[1:]):
                with self.assertRaises(ValueError):
                    solve(paths, a, b, r["plan"], corrupt)

    def test_signed_block(self):
        costs = Costs({1: 1, 2: 1}, {3: 4}, Work())
        self.assertEqual(certify(Tables(), costs, 3, [3], 0, 0, None)[0], -1)

    def test_every_order(self):
        rng = Random(13801)
        count = 0
        for n in range(2, 8):
            paths = list(range(n))
            for _ in range(18):
                a = [rng.randrange(1, 1 << n) for _ in range(7)]
                b = [(m & -m) | rng.randrange(1 << n) for m in a]
                p = Scheduler(paths, a, b, Budget()).solve()
                if p["upper"] != p["lower"]:
                    continue
                try:
                    result = solve(paths, a, b, p)
                except ValueError as exc:
                    if str(exc) != "no witness reaches both bounds":
                        raise
                    continue
                self.assertEqual((p["upper"], result["total"]), brute(paths, a, b))
                replay = solve(paths, a, b, result["plan"], result["blocks"])
                self.assertEqual(replay["total"], result["total"])
                count += 1
        self.assertGreater(count, 30)
