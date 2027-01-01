import unittest
from fractions import Fraction
from itertools import product
from math import comb

from audit import plan


class AuditTests(unittest.TestCase):
    def test_orbits(self):
        for n in range(1, 7):
            names = tuple(map(str, range(n)))
            for r, calls, cap in product(range(n), (1, 2, 3), (1, Fraction(1, 7))):
                design = plan(names, r=r, calls=calls, error=cap)
                p = design.early_probability
                mistakes = [0] * (n + 1)
                total = 0
                for bits in product((False, True), repeat=n):
                    values = dict(zip(names, bits))
                    faults = {k for k in names if values[k]}

                    def inspect(batch):
                        return {k: values[k] for k in reversed(batch)}

                    for early, weight in ((True, p), (False, 1 - p)):
                        if not weight:
                            continue
                        draws = iter([0 if early else p.numerator] if p < 1 and p else [])
                        result = design.run(inspect, draw=lambda m: next(draws, m - 1))
                        self.assertLessEqual(len(result.batches), calls)
                        reads = [k for batch in result.batches for k in batch]
                        self.assertEqual(reads, list(names[:len(reads)]))
                        self.assertEqual(result.unchecked, set(names) - set(reads))
                        self.assertEqual(result.faults, faults.intersection(reads))
                        if len(faults) <= r:
                            self.assertEqual(result.faults, faults)
                        if len(faults) == r:
                            total += weight * len(reads)
                        if result.faults != faults:
                            mistakes[len(faults)] += weight
                risks = [Fraction(v, comb(n, k)) for k, v in enumerate(mistakes)]
                self.assertLessEqual(max(risks), cap)
                self.assertEqual(max(risks), risks[r + 1])
                self.assertEqual(max(risks), design.worst_error)
                self.assertEqual(total / comb(n, r), design.mean_submissions)

    def test_tie_and_mixture_boundary(self):
        design = plan(["a", "b", "c"], r=1, calls=2, error=Fraction(1, 3))
        self.assertEqual(design.early_probability, Fraction(1, 2))
        self.assertEqual(design.mean_submissions, Fraction(8, 3))
        for coin, sizes in ((0, [2, 1]), (1, [3])):
            draws = iter([coin, 2, 1])
            result = design.run(lambda batch: dict.fromkeys(batch, True),
                                draw=lambda m: next(draws))
            self.assertEqual(list(map(len, result.batches)), sizes)
            self.assertFalse(result.unchecked)

    def test_known_order_and_different_continuations(self):
        design = plan(list("abcdef"), r=2, calls=3, error=1)
        for faulty, expected in (("a", ["bcde", "fa"]), ("bc", ["bcde"]),
                                 ("ba", ["bcde", "f", "a"])):
            events = []

            def draw(m):
                events.append(m)
                return 0

            def inspect(batch):
                events.append("".join(batch))
                return {k: k in faulty for k in batch}

            design.run(inspect, draw=draw)
            self.assertEqual(events, [6, 5, 4, 3, 2] + expected)

    def test_zero_default(self):
        design = plan(["x", "y"], r=0, calls=2)
        result = design.run(lambda batch: dict.fromkeys(batch, True),
                            draw=lambda m: self.fail("unexpected randomization"))
        self.assertFalse(result.unchecked)
        self.assertEqual(result.faults, {"x", "y"})

    def test_invalid(self):
        for names, r, calls, error in (
            ([], 0, 1, 0), ("ab", 0, 1, 0), (["a", "a"], 1, 1, 0),
            ([""], 0, 1, 0), (["x"], 1, 1, 0), (["x"], 0, 0, 0),
            (["x"], 0, 1, 0.1), (["x"], 0, 1, -1), (["x"], False, 1, 0),
        ):
            with self.assertRaises(ValueError):
                plan(names, r=r, calls=calls, error=error)
        complete = plan(["x"], r=0, calls=1)
        for bad in ({}, {"x": 0}, {"z": False}, {"x": True, "y": True}, [True]):
            with self.assertRaises(ValueError):
                complete.run(lambda batch: bad)
        partial = plan(["x"], r=0, calls=1, error=Fraction(1, 2))
        for value in (-1, 2, True):
            with self.assertRaises(ValueError):
                partial.run(lambda b: {}, draw=lambda m: value)
