"""Compare paired elimination with exhaustive search over the original physical bits."""

from itertools import product
from random import Random
import unittest

from diagonal_runs import RunProof, sweep
from effect_spectrum import Budget
from paired_radius import closest, recover
from repair_rules import TRUE, labels, valid


def points(runs):
    return [(i, s-i) for l, h, s in runs for i in range(l, h+1)]


def efficient(rows):
    out = []
    for a, b in sorted(set(rows)):
        if not out or b < out[-1][1]:
            out.append((a, b))
    return out


class TestBridge(unittest.TestCase):
    def test_sweep(self):
        rng = Random(850)
        for _ in range(1000):
            raw = []
            for _ in range(rng.randrange(18)):
                l, h = sorted(rng.choices(range(25), k=2))
                raw.append((l, h, h+rng.randrange(30)))
            self.assertEqual(points(sweep(raw, Budget())), efficient(points(raw)))

    def test_origins(self):
        proof = RunProof(Budget())
        u = proof.unit
        a = proof.union([(u, u, i, 3-i, 1 << i) for i in range(4)])
        b = proof.union([(u, u, j, 2-j, 1 << (j+4)) for j in range(3)])
        p = proof.union([(a, b, 2, 1, 0)])
        self.assertEqual(proof.runs[p], [(2, 7, 8)])
        self.assertEqual(proof.closest(p), (4, 4))
        for i in range(2, 8):
            mask = proof.trace(p, i, 8-i)
            self.assertEqual(mask.bit_count(), 2)
            self.assertEqual(sum(k % 4 for k in range(7) if mask >> k & 1), i-2)

    def check(self, x, y, base, final, chunks):
        grid = [dict(zip(x, bits)) for bits in product((False, True), repeat=len(x))]
        obs = {j: q for j, (_, q, _) in enumerate(chunks)}

        def observation(s):
            return labels(s, obs)

        def distances(donor):
            starts = [v for v in grid if valid(v, base) and observation(donor) == observation(v)]
            return [(f, min(sum(v[i] != f[i] for i in x) for v in starts))
                    for f in grid if valid(f, final)]

        left, right = distances(x), distances(y)
        radii = []
        for physical in (False, True):
            expected = efficient((i, j) for l, i in left for r, j in right
                                 if (l == r if physical else observation(l) == observation(r)))
            result = closest(x, y, base, final, chunks, physical, Budget())
            if not expected:
                self.assertIsNone(result)
                radii.append(None)
                continue
            self.assertEqual(points(result.runs), expected)
            self.assertEqual(result.pair, min(expected, key=lambda p: (max(p), sum(p), p)))
            a, b = recover(x, y, base, final, chunks, result)
            self.assertEqual(observation(a[1]), observation(b[1]))
            if physical:
                self.assertEqual(a[1], b[1])
            radii.append(result.radius)
        return radii

    def test_exhaustive(self):
        rng = Random(848)
        keys = range(1, 5)
        grid = [dict(zip(keys, s)) for s in product([True, False], repeat=4)]

        def row():
            return tuple(rng.choice([*keys, -1, -2, -3, -4, TRUE, -TRUE])
                         for _ in range(rng.randrange(1, 4)))

        for _ in range(300):
            x, y = rng.choices(grid, k=2)
            base = {r for r in [row() for _ in range(6)] if valid(x, [r]) and valid(y, [r])}
            final = base | {row() for _ in range(rng.randrange(4))}
            chunks = [(0, row(), 1) for _ in range(rng.randrange(7))]
            self.check(x, y, base, final, chunks)

    def test_sharp_gap(self):
        for n in range(2, 5):
            x = dict.fromkeys(range(1, n+1), False)
            y = {i: i > 1 for i in x}
            tied = {(i, -2) for i in range(3, n+1)} | {(-i, 2) for i in range(3, n+1)}
            self.assertEqual(self.check(x, y, tied, tied | {(1,)},
                                        [(0, (1,), 1), (0, (-1, 2), 1)]), [1, n])

    def test_reversal(self):
        x, y = {1: False}, {1: True}
        chunks = [(0, (1,), 1), (0, (-1,), 1)]
        self.assertEqual(self.check(x, y, set(), {(1,)}, chunks), [1, 1])
        self.assertEqual(self.check(x, y, set(), {(1,), (-1,)}, chunks), [None, None])
        self.assertEqual(self.check(x, y, set(), set(), []), [0, 0])


if __name__ == "__main__":
    unittest.main()
