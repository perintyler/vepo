import unittest

from C import order, remap, restore


class OrderTests(unittest.TestCase):
    def test_distinct_rule_bits_and_duplicate_signals(self):
        signals = [((0, 2), 0, 0)] * 2
        rules = [((1, 3), "PPPP"), ((3, 1), "PPPP")]
        self.assertEqual(order(5, signals, rules), (4, 1, 3, 0, 2))

    def test_open_scope_count_breaks_width_tie(self):
        signals = [((1, 2), 0, 0)]
        rules = [((0, 3), "PPPP"), ((3, 0), "PPPP")]
        self.assertEqual(order(4, signals, rules), (1, 2, 0, 3))
        self.assertEqual(order(0, [((), 1, 1)], [((), "U")]), ())
        self.assertEqual(order(3, [((2,), 1, 1)], [((), "U")]), (0, 1, 2))

    def test_remapping_preserves_scope_order_and_tables(self):
        permutation = (2, 0, 1)
        signals = [((1, 0, 2), 2, -3), ((), 0, 0)]
        rules = [((2, 1), "FUPP"), ((1, 0), "PFUP"), ((), "P")]
        self.assertEqual(remap(permutation, signals, rules), (
            [((2, 1, 0), 2, -3), ((), 0, 0)],
            [((0, 2), "FUPP"), ((2, 1), "PFUP"), ((), "P")],
        ))
        self.assertEqual(restore(permutation, 0b011), 0b101)
        self.assertEqual(restore(permutation, 0), 0)
