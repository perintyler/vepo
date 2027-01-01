import unittest
from itertools import permutations

from permutation import _cuts, recover
from reads import Source
from witness import Probe


def panel(p):
    return tuple(tuple(Probe(Source("a" * 64, f"r{i}/c{j}.py"), hit == j)
                       for j in range(len(p))) for i, hit in enumerate(p))


def clean(delta, names):
    return dict.fromkeys(names, False)


def solve(probes, inspect=clean):
    return recover(probes, trusted_permutation=True, inspect=inspect)


class PermutationTest(unittest.TestCase):
    def test_small(self):
        for n in range(1, 7):
            for p in permutations(range(n)):
                r = solve(panel(p))
                self.assertEqual(r.columns, p)
                self.assertLessEqual(r.sources, n * (n - 1) // 2)
                self.assertEqual(sum(map(len, r.batches)), r.sources)
                h = n * (n - 1) // 2
                for wave in r.batches:
                    self.assertTrue(wave)
                    self.assertGreater(h, 0)
                    h = h * 4 // 5

    def test_parallel_cuts(self):
        self.assertEqual(_cuts([0, 0, 1]), {1, 2})
        r = solve(panel(tuple(range(16))))
        self.assertEqual(tuple(map(len, r.batches)), (64, 32, 16, 8))
        self.assertEqual(r.sources, 120)
        self.assertEqual(solve(panel((0,))).batches, ())

    def test_fetch(self):
        seen = []

        def inspect(delta, names):
            self.assertEqual(delta, "a" * 64)
            self.assertLessEqual(len(names), 64)
            seen.extend(names)
            hits = {"r0/c1.py", "r1/c0.py"} | {f"r{i}/c{i}.py" for i in range(2, 20)}
            return {path: path in hits for path in names}

        r = solve(panel((None,) * 20), inspect)
        self.assertEqual(r.columns, (1, 0, *range(2, 20)))
        self.assertEqual(len(set(seen)), len(seen))
        self.assertEqual(r.sources, len(seen))

    def test_trust_boundary(self):
        p = panel((None, None))
        with self.assertRaises(ValueError):
            recover(p, trusted_permutation=1, inspect=clean)
        # False margins can pass when the unseen files disagree with the promise.
        self.assertEqual(solve(p).columns, (0, 1))
        with self.assertRaises(ValueError):
            solve(panel((0, 1, 0, 0)))
        with self.assertRaises(ValueError):
            solve(p, lambda delta, names: {})
        with self.assertRaises(ValueError):
            solve(p, lambda delta, names: dict.fromkeys(names, 1))

    def test_validate_before_reading(self):
        p = panel((0, 1))

        def broken(*args):
            self.fail("called observer")

        for bad in ((), [p], p[:1], (p[0], p[0]), (p[0], (p[1][0], None)),
                    ((Probe(Source("a", "x.py")),),),
                    ((Probe(Source("a" * 64, "../x.py")),),)):
            with self.assertRaises(ValueError):
                solve(bad, broken)
