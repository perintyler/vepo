import ctypes as c
from fractions import Fraction
from itertools import combinations
import unittest

from budget_index import compile_budget, native, verify
from joint_plan import choose
from joint_profile import analyze
from spelling_cost import Work


class BudgetIndexTest(unittest.TestCase):
    def build(self, pairs, stable, values):
        base, gains, roots = analyze(pairs, stable, values, Work())
        curve = []
        for k in range(len(pairs)+1):
            curve.append(max((choose(gains, roots, pool)[0], pool)
                             for pool in combinations(range(len(pairs)), k)))
        src, _, models, plan, expected = compile_budget(
            pairs, stable, values, base, gains, roots, curve, Work())
        verify(src, pairs, stable, models, plan, expected, Work())
        return src, expected

    def test_flag_changes_only_queries(self):
        pairs = [(set(), {b"aaa"}), (set(), set())]
        data = {b"aba": {0: 4, 1: -3}, b"aab": {0: 0, 2: 2}}
        src, expected = self.build(pairs, {b"ab"}, data)
        self.assertEqual(expected, [Fraction(3, 2), Fraction(5, 4), Fraction(5, 4)])
        with native(src) as f:
            state = c.create_string_buffer(f.size_state())
            f.init(state)
            f.select_budget.argtypes = f.toggle.argtypes
            self.assertEqual(f.toggle(state, 0), 0)
            for k in (0, 1, 2, 0):
                self.assertEqual(f.select_budget(state, k), 0)
                self.assertEqual(f.lookup(state, b"ax", 2) & 1, 0)
                self.assertEqual(f.lookup(state, b"ab", 2), 5)
                if k:
                    self.assertEqual(f.lookup(state, b"aba", 3), 2)
                    self.assertEqual(f.toggle(state, 1), 0)
                    self.assertEqual(f.lookup(state, b"aab", 3), 2)
                    self.assertEqual(f.toggle(state, 1), 0)

    def test_provider_also_changes_counts(self):
        pairs = [({b"aaa"}, {b"abb"}), ({b"aaa", b"aab"}, {b"aba"})]
        data = {b"aab": {0: 7, 1: -1, 2: 2}, b"aaa": {0: 3, 1: -2},
                b"abb": {0: 1, 2: 10}}
        _, expected = self.build(pairs, set(), data)
        self.assertEqual(expected[-1], Fraction(127, 4))

    def test_no_samples(self):
        self.build([(set(), set())], {b"ab"}, {})


if __name__ == "__main__":
    unittest.main()
