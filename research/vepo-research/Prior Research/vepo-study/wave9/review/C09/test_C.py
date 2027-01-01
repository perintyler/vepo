import unittest

from C import order, remap, restore


class OrderingTests(unittest.TestCase):
    def test_empty_scopes_and_singletons_have_zero_width(self):
        self.assertEqual(order(0, [((), 7, -3)], [((), "F")]), ())
        self.assertEqual(
            order(60, [((3,), 7, -3)], [((2,), "UF")]), tuple(range(60))
        )

    def test_duplicate_signal_rows_contribute_individually(self):
        signals = [((0, 2), 1, 1), ((0, 2), 1, 1), ((1, 2), 0, -9)]
        self.assertEqual(order(3, signals, []), (1, 2, 0))

    def test_duplicate_rule_rows_increase_open_scope_count(self):
        rules = [((0, 1), "PPPP"), ((0, 1), "PPPP"), ((1, 2), "FUPP")]
        self.assertEqual(order(3, [], rules), (2, 1, 0))

    def test_open_rules_share_assigned_bits(self):
        rules = [((0, 1), "PPPP"), ((0, 2), "PPPP")]
        signals = [((1, 2), 0, 0), ((1, 2), 0, 0)]
        self.assertEqual(order(3, signals, rules), (0, 1, 2))

    def test_remap_preserves_member_order_and_round_trips_masks(self):
        permutation = (3, 0, 2, 1)
        signals = [((1, 3, 0), 2, -5), ((), 4, 5), ((1, 3, 0), 2, -5)]
        rules = [((0, 1), "PFUP"), ((3,), "UP"), ((), "F")]
        new_signals, new_rules = remap(permutation, signals, rules)
        self.assertEqual(
            new_signals, [((3, 0, 1), 2, -5), ((), 4, 5), ((3, 0, 1), 2, -5)]
        )
        self.assertEqual(new_rules, [((1, 3), "PFUP"), ((0,), "UP"), ((), "F")])
        self.assertEqual(
            remap((1, 3, 2, 0), new_signals, new_rules), (signals, rules)
        )
        for mask in range(16):
            remapped = sum((mask >> bit & 1) << pos
                           for pos, bit in enumerate(permutation))
            self.assertEqual(restore(permutation, remapped), mask)
        self.assertEqual(restore((), 0), 0)
