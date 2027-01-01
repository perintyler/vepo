import random
import unittest
from collections import Counter

from preference import Limits, Preferences


def brute(n, rules, cubes, compiled):
    def holds(x, v):
        return bool(x & (1 << (abs(v) - 1))) == (v > 0)

    family = [x for x in range(1 << n)
              if all(holds(x, a) or holds(x, b) for a, b in rules)]
    subset = [x for x in family if any(all(holds(x, v) for v in pin) for pin in cubes)]
    result = Counter()
    for p in range(1 << n):
        dist, winner = min(((p ^ x).bit_count(), x) for x in family)
        if compiled.score(p) != p.bit_count() - dist or compiled.least(p) != winner:
            raise AssertionError((rules, p, winner))
        if subset:
            result[min((p ^ x).bit_count() for x in subset) - dist] += 1
    return dict(result) if subset else None


class PreferenceTests(unittest.TestCase):
    def test_exhaustive_signs(self):
        rng = random.Random(218)
        for n in range(1, 8):
            bits = list(range(1, n + 1))
            for _ in range(20):
                rules = [(-a, b) for a in bits for b in bits if rng.randrange(5) == 0]
                rng.shuffle(bits)
                compiled = Preferences(n, rules, bits)
                cubes = [[i * rng.choice((-1, 1)) for i in bits if rng.randrange(3) == 0]
                         for _ in range(rng.randrange(1, 6))]
                self.assertEqual(compiled.loss(cubes), brute(n, rules, cubes, compiled))
                self.assertEqual(compiled.loss([()]), {0: 1 << n})

    def test_conflicts_and_cycles(self):
        p = Preferences(3, [(-1, 2), (-2, 1), (-2, 3)])
        self.assertIsNone(p.loss([(2, -1), (1, -3), (1, -1)]))
        self.assertIsNone(p.loss([]))
        self.assertEqual(p.loss([(-1,), (3,)]), {0: 8})
        self.assertEqual(p.loss([(1, -3), (2,)]), p.loss([(1,)]))
        self.assertEqual(p.least(3), 7)

    def test_tie_change(self):
        old = Preferences(3, [(-2, 3)])
        new = Preferences(3, [(-2, 3), (-1, 2)])
        self.assertEqual(old.score(3), new.score(3))
        self.assertEqual((old.least(3), new.least(3)), (1, 7))
        self.assertEqual(old.loss([(-1,), (2,)]), {0: 6, 1: 2})

    def test_free(self):
        p = Preferences(76, [])
        self.assertEqual(p.loss([(-1,), (76,)]), {0: 3 << 74, 1: 1 << 74})
        self.assertEqual(p.loss([(1, -76)]), {0: 1 << 74, 1: 1 << 75, 2: 1 << 74})
        self.assertEqual(p.least(1 << 75), 1 << 75)

    def test_input_validation(self):
        for args in [(0, []), (97, []), (2, [(1, 2)]), (2, [(-3, 2)]),
                     (2, [], [1, 1]), (1, [(-1, True)])]:
            with self.assertRaises(ValueError):
                Preferences(*args)
        p = Preferences(3, [])
        for mask in (-1, 8, 1.0, True):
            with self.assertRaises(ValueError):
                p.least(mask)
        for item in (0, 4, -4, False, 1.0):
            with self.assertRaises(ValueError):
                p.loss([(), (item,)])

    def test_exhaustion_preserves_compiler(self):
        with self.assertRaises(OverflowError):
            Preferences(4, [], limits=Limits(nodes=2))
        with self.assertRaises(OverflowError):
            Preferences(4, [], limits=Limits(calls=2))
        p = Preferences(4, [], limits=Limits(transitions=1))
        with self.assertRaises(OverflowError):
            p.loss([(1, 2)])
        self.assertEqual(p.loss([()]), {0: 16})
        self.assertEqual(p.score(15), 4)
        with self.assertRaises(OverflowError):
            p.loss([()] * 257)


if __name__ == "__main__":
    unittest.main()
