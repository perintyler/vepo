import unittest

from D import explain


class ExplainTests(unittest.TestCase):
    def test_no_choices_and_empty_scopes(self):
        self.assertEqual(explain(0, [((), 5, -3)], [], 0), ("P", 0, 0, ()))
        self.assertEqual(
            explain(0, [], [((), "P"), ((), "U"), ((), "F")], 0),
            ("F", 0, 0, ()),
        )

    def test_signed_and_shared_signals_with_rule_repairs(self):
        signals = [
            ((0, 1), 7, 11), ((2,), 3, -4), ((4, 3), 5, 8),
            ((2,), 2, 1), ((), 999, 999),
        ]
        rules = [((2, 0), "PPUF"), ((1, 4), "PUPP")]
        self.assertEqual(
            explain(5, signals, rules, 0b10111),
            ("F", 17, 16, (("P", 0, 0), ("F", 0, 0), ("U", 5, -3),
                          None, ("F", 5, 8))),
        )
        self.assertEqual(explain(5, signals, rules, 0), ("P", 0, 0, (None,) * 5))

    def test_removal_can_fail_even_when_initial_rule_passes(self):
        self.assertEqual(
            explain(3, [], [((), "U"), ((2,), "FP")], 0b101),
            ("U", 0, 0, (("U", 0, 0), None, ("F", 0, 0))),
        )

    def test_wide_signal_and_duplicate_rows(self):
        signal = (tuple(reversed(range(2000))), 7, -9)
        self.assertEqual(
            explain(2000, [signal, signal], [], 1 << 1999),
            ("P", 14, -18, (None,) * 1999 + (("P", 14, -18),)),
        )
