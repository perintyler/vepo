import unittest

from D import explain


class ExplainTests(unittest.TestCase):
    def test_repairs_and_signed_signal_differences(self):
        signals = [
            ((2, 0), 7, 11),
            ((3, 1), 5, -4),
            ((1,), 2, 3),
            ((1,), 2, 3),
            ((4,), 1, -8),
            ((), 300, 300),
            ((3,), 9, 10),
        ]
        rules = [
            ((2, 3, 0), "PPPPPFPP"),
            ((0,), "PU"),
            ((4, 1), "PPUP"),
        ]
        self.assertEqual(
            explain(5, signals, rules, 0b10111),
            ("F", 17, 5, (("P", 0, 0), ("F", 9, 2), ("U", 0, 0), None, ("F", 1, -8))),
        )

    def test_removal_can_introduce_failure(self):
        rule = ((0, 1), "PFUP")
        self.assertEqual(
            explain(2, [], [rule, rule], 3),
            ("P", 0, 0, (("U", 0, 0), ("F", 0, 0))),
        )

    def test_empty_inputs_and_constant_rules(self):
        self.assertEqual(explain(0, [], [], 0), ("P", 0, 0, ()))
        self.assertEqual(explain(0, [], [((), "U"), ((), "F")], 0), ("F", 0, 0, ()))
        self.assertEqual(
            explain(1, [((0,), 2, 3)], [((), "U"), ((0,), "PF")], 1),
            ("F", 2, 3, (("U", 2, 3),)),
        )

    def test_wide_signal_with_one_selected_member(self):
        width = 2000
        signal = (tuple(range(width)), 10**80, -(10**70))
        verdict, cost, value, lost = explain(width, [signal], [], 1 << (width - 1))
        self.assertEqual((verdict, cost, value), ("P", signal[1], signal[2]))
        self.assertEqual(lost, (None,) * (width - 1) + (("P", cost, value),))


if __name__ == "__main__":
    unittest.main()
