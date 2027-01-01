import itertools
import random
import unittest

from floors import Budget, at_least, frontier


class FloorTests(unittest.TestCase):
    def test_exhaustive(self):
        rng = random.Random(2728)
        for n in range(1, 8):
            for _ in range(10):
                rules = [(-i, j) for i in range(1, n + 1) for j in range(1, n + 1)
                         if i != j and rng.randrange(5) == 0]
                gains = [rng.randint(-5, 5) for _ in range(n)]
                anchor = rng.choice([None, None, rng.getrandbits(n)])
                on = rng.getrandbits(n) & rng.getrandbits(n)
                off = rng.getrandbits(n) & ~on
                feasible = {}
                for x in range(1 << n):
                    if any(x >> (-i - 1) & 1 and not x >> (j - 1) & 1 for i, j in rules):
                        continue
                    if on & ~x or off & x:
                        continue
                    feasible[x] = sum(g for i, g in enumerate(gains) if x >> i & 1)
                expected = {}
                for states in itertools.product(range(3), repeat=n):
                    low = sum(1 << i for i, v in enumerate(states) if v == 1)
                    high = sum(1 << i for i, v in enumerate(states) if v != 0)
                    if anchor is not None and (low & ~anchor or anchor & ~high):
                        continue
                    free = high ^ low
                    enabled = free
                    worst = float("inf")
                    while (low | enabled) in feasible:
                        worst = min(worst, feasible[low | enabled])
                        if not enabled:
                            k = free.bit_count()
                            point = (worst, -high, -low)
                            expected[k] = max(point, expected.get(k, point))
                            break
                        enabled = (enabled - 1) & free
                result = frontier(gains, rules, on=on, off=off, anchor=anchor)
                self.assertEqual(expected, {m.optional.bit_count(): (m.guaranteed, -m.high, -m.low)
                                            for m in result})
                for floor in range(-6, 7):
                    wanted = next((m for m in reversed(result) if m.guaranteed >= floor), None)
                    self.assertEqual(at_least(result, floor), wanted)

    def test_unsupported(self):
        rules = [(-i, j) for i in (1, 2, 3) for j in (4, 5)]
        table = frontier([0, 0, 0, -1, -1], rules)
        self.assertEqual([m.guaranteed for m in table], [0, -1, -2, -2])
        self.assertEqual(at_least(table, -1).optional.bit_count(), 1)

    def test_ternary_gate(self):
        with self.assertRaisesRegex(ValueError, "not certified"):
            frontier([1, 2, 3], [(-1, 2, 3)])
        f = [(-1, 2), (-2, 3)]
        self.assertEqual(frontier([1, 2, 3, 4], f),
                         frontier([1, 2, 3, 4], f + [(-1, 3, 4)]))

    def test_fixed_and_limits(self):
        self.assertEqual(frontier([1, 1], [(-1, 2)], on=1, off=2), ())
        self.assertEqual(frontier([], [])[0].guaranteed, 0)
        self.assertEqual(len(frontier([-1, 1], [(-1, 2), (-2, 1)])), 1)
        self.assertEqual(frontier([1], [], anchor=0, on=1), ())
        for key in ("max_states", "max_labels", "max_candidates", "max_steps"):
            with self.assertRaises(OverflowError):
                frontier([1] * 4, [], budget=Budget(**{key: 1}))


if __name__ == "__main__":
    unittest.main()
