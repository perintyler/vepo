import itertools
import unittest

from planner import plan


def exhaustive_frontier(n, signals, rules, budget):
    smallest_masks = {}
    for mask in range(1 << n):
        selected = {bit for bit in range(n) if mask & (1 << bit)}
        if not all(
            table[sum(1 << position for position, bit in enumerate(scope) if bit in selected)] == "P"
            for scope, table in rules
        ):
            continue
        active = [(cost, value) for scope, cost, value in signals if selected.intersection(scope)]
        point = (sum(cost for cost, _ in active), sum(value for _, value in active))
        if point[0] <= budget:
            smallest_masks.setdefault(point, mask)

    return tuple(
        (cost, value, mask)
        for (cost, value), mask in sorted(smallest_masks.items())
        if not any(
            (other_cost, other_value) != (cost, value)
            and other_cost <= cost
            and other_value >= value
            for other_cost, other_value in smallest_masks
        )
    )


class PlannerTests(unittest.TestCase):
    def assert_all_orders(self, n, signals, rules, budgets):
        signals_before = signals.copy()
        rules_before = rules.copy()
        for budget in budgets:
            expected = exhaustive_frontier(n, signals_before, rules_before, budget)
            with self.subTest(n=n, signals=signals_before, rules=rules_before, budget=budget):
                self.assertEqual(plan(n, signals, rules, budget), expected)
                self.assertEqual(signals, signals_before)
                self.assertEqual(rules, rules_before)
            for permutation in itertools.permutations(range(n)):
                with self.subTest(
                    n=n, signals=signals_before, rules=rules_before,
                    budget=budget, permutation=permutation,
                ):
                    self.assertEqual(plan(n, signals, rules, budget, permutation), expected)
                    self.assertEqual(signals, signals_before)
                    self.assertEqual(rules, rules_before)

    def test_empty_instance_and_constant_rules(self):
        for n in (0, 2):
            for verdict in ("P", "U", "F"):
                self.assert_all_orders(n, [((), 2, 400)], [((), "P"), ((), verdict)], (0, 2))
        self.assert_all_orders(0, [], [], (0,))

    def test_all_two_bit_rule_tables_in_both_scope_orders(self):
        signals = [((0, 1), 3, 8), ((1, 0), 3, 8), ((0,), 0, -5), ((1,), 0, 2)]
        for table in itertools.product("PUF", repeat=4):
            for scope in ((0, 1), (1, 0)):
                self.assert_all_orders(2, signals, [(scope, "".join(table))], (0, 5, 6, 7))

    def test_overlapping_scopes_duplicate_rows_and_sparse_costs(self):
        large = 10**70
        signals = [
            ((3, 1, 0), large, 3 * large),
            ((3, 1, 0), large, 3 * large),
            ((2, 0), 0, -4),
            ((2,), 3, 9),
            ((1, 2), 1, 3),
            ((3,), 1, -large),
            ((), 0, large**2),
        ]
        rules = [((2, 0, 3), "PPUPPFPP"), ((3, 1), "PFUP"), ((3, 1), "PFUP"), ((), "P")]
        self.assert_all_orders(4, signals, rules, (0, 3, 4, 2 * large - 1, 2 * large, 2 * large + 4))

    def test_automatic_order_tie_uses_original_mask(self):
        from planner import combine, layout

        signals = [((0, 1), 1, 5), ((0, 2), 1, 1), ((1,), 1, 1)]
        # Bits 0 and 1 tie at cost 2. Layout reverses their relative order.
        self.assertEqual(layout(3, combine(signals), []), (1, 0, 2))
        expected = ((0, 0, 0), (1, 1, 4), (2, 6, 1))
        self.assertEqual(plan(3, signals, [], 2), expected)
        self.assert_all_orders(3, signals, [], (0, 1, 2))

    def test_prefix_tie_keeps_original_mask_for_later_choices(self):
        signals = [((0, 2), 1, 5), ((1,), 1, 9)]
        self.assertEqual(plan(3, signals, [], 2, (2, 0, 1)), ((0, 0, 0), (1, 9, 2), (2, 14, 3)))
        self.assert_all_orders(3, signals, [], (0, 1, 2))

    def test_tie_compares_whole_original_masks(self):
        signals = [((2, 0), 1, 5)]
        # Eligible masks 3 and 4 tie, and bit 2 matters more than both lower bits together.
        rules = [((1, 2, 0), "FFPFFPFF")]
        self.assertEqual(plan(3, signals, rules, 1, (2, 0, 1)), ((1, 5, 3),))
        self.assert_all_orders(3, signals, rules, (0, 1, 2))


if __name__ == "__main__":
    unittest.main()
