from fractions import Fraction
from itertools import product
from math import exp, log, log1p
import unittest

from ancestry import Extension, component, plan, run


P = Fraction(1, 2)
ROOT = "0" * 64


def extend(parent, index):
    return Extension(index, parent, f"{index:064x}")


def evaluate(parents, p):
    """Independent bottom-up computation for a topologically ordered tree."""
    depths = [0]
    failure = [Fraction(1)] * (len(parents) + 1)
    leaves = set(range(1, len(parents) + 1)) - set(parents)
    for parent in parents:
        depths.append(depths[parent] + 1)
    for i in reversed(range(1, len(parents) + 1)):
        failure[parents[i - 1]] *= 1 - p if i in leaves else 1 - p + p * failure[i]
    return failure[0], {depths[i] for i in leaves}, tuple(sorted(leaves))


class AncestryTests(unittest.TestCase):
    def test_exhaustive(self):
        p = Fraction(2, 3)
        trees = []
        for n in range(1, 7):
            for parents in product(*(range(i) for i in range(1, n + 1))):
                failure, depths, tips = evaluate(parents, p)
                if len(depths) == 1:
                    trees.append((n, depths.pop(), len(tips), failure))
        for h, fee in product((1, 2, 3), (0, 1)):
            for budget in range(h + fee, 7):
                optimum = min(f for n, d, m, f in trees if d == h and n + fee*m <= budget)
                result = plan(h, budget, p, fee=fee)
                self.assertEqual(optimum, result.failure)
                self.assertEqual(evaluate(result.parents, p), (optimum, {h}, result.leaves))
                self.assertEqual(len(result.parents) + fee*len(result.leaves), result.cost)
                self.assertLessEqual(result.cost, budget)

    def test_irregular(self):
        result = plan(2, 5, P)
        self.assertEqual(result.failure, Fraction(15, 32))
        self.assertEqual(len(result.leaves), 3)

    def test_continuous(self):
        for height, price, width, rate in [
            (0.25, 0, 1, 6.0347661978), (2, 0, 4, 0.0852461993),
            (2, 1, 2, 0.0502535510), (4, 0, 8, 0.0070727959),
        ]:
            c = component(height, price=price)
            self.assertAlmostEqual(c.rate, rate, places=9)
            self.assertEqual(2**len(c.lengths), width)
            self.assertAlmostEqual(c.stem + sum(c.lengths), height)
            self.assertGreater(min((c.stem,) + c.lengths), 0)
            work = c.stem + price*width
            success = 1
            for i in reversed(range(len(c.lengths))):
                work += 2**(i+1) * c.lengths[i]
                z = success * exp(-c.lengths[i])
                success = z*(2-z)
            self.assertAlmostEqual(-log1p(-success*exp(-c.stem))/work, c.rate)
        for fee in (0, 1):
            grid = plan(4, 14, P, fee=fee)
            upper = component(4*log(2), price=fee*log(2))
            self.assertLessEqual(-log(grid.failure)/(grid.cost*log(2)), upper.rate + 1e-12)

    def test_inputs(self):
        for args in [(0, 2, P), (1, 257, P), (1, 2, .5), (2, 1, P),
                     (True, 2, P), (1, 1, Fraction(1)), (1, 2, Fraction(1, 2**65))]:
            with self.assertRaises(ValueError):
                plan(*args)
        for value in (float("nan"), 0, True, 13):
            with self.assertRaises(ValueError):
                component(value)

    def test_bind_before_check(self):
        calls = []

        def bind(parent, index):
            calls.append(("bind", parent, index))
            return extend(parent, index)

        def check(delta, panel):
            calls.append(("check", delta))
            return {name: True for name in panel}

        trial = run(ROOT, ["a.py"], bind, depth=2, budget=3, survival=P, inspect=check)
        a, b, c = trial.extensions
        self.assertEqual(calls, [("bind", ROOT, 1), ("bind", a.saved, 2),
                                 ("bind", a.saved, 3), ("check", b.saved), ("check", c.saved)])
        self.assertEqual(trial.checks, ((b.saved, ("a.py",)), (c.saved, ("a.py",))))

    def test_invalid_receipts(self):
        for bad in (lambda p, i: extend(p, min(i, 2)),
                    lambda p, i: Extension(i, p, f"{min(i, 2):064x}"),
                    lambda p, i: extend(ROOT, i),
                    lambda p, i: Extension(i, p, "short"),
                    lambda p, i: Extension(i, p, ROOT)):
            with self.assertRaises(ValueError):
                run(ROOT, ["a.py"], bad, depth=2, budget=3, survival=P,
                    inspect=lambda *_: self.fail("checked before binding"))
        for labels in ({}, {"a.py": 0}, {"a.py": False, "b.py": False}):
            with self.assertRaises(ValueError):
                run(ROOT, ["a.py"], extend, depth=2, budget=3, survival=P,
                    inspect=lambda *_: labels)
