from fractions import Fraction as Q
from itertools import product
import unittest

from inspection import optimize, partition, plan, run


class InspectionTests(unittest.TestCase):
    targets = ("0" * 64, "1" * 64)
    paths = ("a.py", "b.py", "c.py")
    rate = Q(1, 2)

    def test_mean_and_cap_disagree(self):
        self.assertEqual(partition(3, 2), (1, 2))
        self.assertEqual(plan(2, (1, 2), self.rate).cap, 6)
        best = optimize(2, 3, 2, self.rate)
        self.assertEqual((best.widths, best.cap, best.threshold), ((2, 1), 5, 1))
        self.assertEqual(best.false_alarm, Q(1, 4))
        self.assertEqual(best.worst_miss, Q(1, 4))

    def test_exact_null_against_all_words(self):
        for widths in [(3,), (1, 2), (2, 1), (1, 1, 1)]:
            design = plan(2, widths, self.rate)
            reject = smaller = 0
            for bits in product((False, True), repeat=6):
                def inspect(delta, names):
                    offset = 3 * self.targets.index(delta)
                    return {p: bits[offset + self.paths.index(p)] for p in names}
                result = run(self.targets, self.paths, widths, self.rate, inspect=inspect)
                self.assertLessEqual(result.reads, design.cap)
                reject += result.decision != "retain"
                cost = empty = 0
                for start in (0, 3):
                    for w in widths:
                        cost += w
                        if not all(bits[start:start + w]):
                            break
                        start += w
                    else:
                        empty += 1
                self.assertEqual(result.decision == "retain",
                                 cost <= design.cap and empty < design.threshold)
                smaller += cost >= design.cap or empty >= design.threshold
            self.assertEqual(design.false_alarm, Q(reject, 64))
            self.assertGreater(Q(smaller, 64), Q(1, 4))

    def test_multitrial_threshold(self):
        designs = [plan(8, partition(4, r), self.rate) for r in (1, 2, 3)]
        self.assertEqual([p.cap for p in designs], [32, 23, 18])
        self.assertTrue(all(p.threshold == 3 and p.worst_miss == Q(37, 256)
                            for p in designs))

    def test_overflow_before_dispatch(self):
        calls = []
        def inspect(delta, names):
            calls.append((delta, names))
            return dict.fromkeys(names, True)
        result = run(self.targets, self.paths, (2, 1), self.rate, inspect=inspect)
        self.assertEqual((result.decision, result.reads), ("reject-cap", 4))
        self.assertEqual(calls, [(d, self.paths[:2]) for d in self.targets])

    def test_malformed(self):
        for args in [(1, (3,), self.rate), (2, (2,), self.rate),
                     (2, (True, 2), self.rate), (2, (1, 2), .5)]:
            with self.assertRaises(ValueError):
                plan(*args)
        with self.assertRaises(ValueError):
            optimize(100, 60, 8, self.rate)
        def bad(delta, names):
            return {}
        for targets in [self.targets, self.targets[:1] * 2, ("draft", self.targets[1])]:
            with self.assertRaises(ValueError):
                run(targets, self.paths, (2, 1), self.rate, inspect=bad)

    def test_bad_target_before_dispatch(self):
        def forbidden(*args):
            self.fail("dispatch before complete validation")
        with self.assertRaises(ValueError):
            run((self.targets[0], "bad"), self.paths, (2, 1), self.rate, inspect=forbidden)
