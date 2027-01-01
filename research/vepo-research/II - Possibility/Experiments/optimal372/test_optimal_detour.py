import unittest
from itertools import combinations, product

from detour import valid
from detour_bounds import closure, decode, patterns, pool
from optimal_detour import CASES, PLAN, Policy, choose, cover, signed
from order_blocks import Work


class TestOptimalDetour(unittest.TestCase):
    def test_complete_pattern_projection(self):
        clauses = [(a, b) for i, j in combinations(range(1, 4), 2)
                   for a, b in product((i, -i), (j, -j))]
        order = [1, -3, 2]
        states = [{i for i in (1, 2, 3) if mask >> (i-1) & 1} for mask in range(8)]
        for selected in range(1 << len(clauses)):
            rules = [r for j, r in enumerate(clauses) if selected >> j & 1]
            feasible = [s for s in states if valid(s, rules)]
            masks = {frozenset(abs(x) for x in order if (abs(x) in s) != (x > 0))
                     for s in feasible}
            self.assertEqual(set(patterns(rules, order, Work())), masks)
            self.assertTrue({m & {1, 3} for m in masks} <= set(patterns(rules, order[:2], Work())))

    def test_cycle(self):
        labels = {i: {i} for i in range(1, 5)}
        cycle = (1, 2, 3)
        rules = [(-1, 2), (-2, 3, 4), (-3, 1)]
        self.assertEqual(pool(cycle, rules, labels, set(), {1, 2, 3}), {4})
        with self.assertRaises(ValueError):
            pool(cycle, rules, labels, {4}, set(labels))
        with self.assertRaises(ValueError):
            pool(cycle, rules[:-1], labels, set(), {1, 2, 3})
        labels[3] = {2}
        with self.assertRaises(ValueError):
            pool(cycle, rules, labels, set(), {1, 2, 3})

    def test_incomplete_policy(self):
        high = frozenset([1534, 1247, 211, 122, 205, 1240, 1599, 206, 217])
        other = frozenset([1534, 1247, 211, 125, 205, 1240, 1599, 213])
        self.assertEqual(cover([high, other]), 7)
        for i in (1, 2):
            self.assertGreater(cover([high, other], CASES[:i] + CASES[i+1:]), 7)
        self.assertEqual(choose(high), (7, 1))
        self.assertEqual(choose(other), (7, 2))

    def test_initial_consequences(self):
        labels = {abs(x): {abs(x)} for x in signed(PLAN)}
        labels[4] = {4}
        rule = Policy(-122, (1247, 1240), labels, [(122, 4)], Work())
        self.assertEqual(rule.fixed, {4})
        with self.assertRaises(ValueError):
            rule.route({122}, {4})
        with self.assertRaises(ValueError):
            rule.route(set(), {4})
        with self.assertRaises(ValueError):
            closure([(122, 4)], {-122, -4}, Work())

    def test_invalid_bits(self):
        for mask in ("0x1", "0x10", "-1", "0x4"):
            with self.assertRaises(ValueError):
                decode(mask, {1, 3})
        self.assertEqual(decode("0xa", {1, 3}), {1, 3})


if __name__ == "__main__":
    unittest.main()
