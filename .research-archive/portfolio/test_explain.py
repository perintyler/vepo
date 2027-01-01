import unittest

from explain import explain


class ExplainTests(unittest.TestCase):
    def test_repairs_and_signed_disjoint_marginals(self):
        signals = [((1, 0, 2), 5, 100), ((0,), 7, -4), ((0,), 1, -8),
                   ((2, 3), 9, 11), ((), 800, 900)]
        rules = [((1, 0), "PPUF"), ((2,), "UP")]
        self.assertEqual(explain(4, signals, rules, 0b0111),
                         ("F", 22, 99, (("P", 8, -12), ("U", 0, 0),
                                        ("F", 9, 11), None)))

    def test_removal_can_worsen_verdict_and_empty_rules_persist(self):
        self.assertEqual(explain(2, [], [((), "U"), ((0,), "FP")], 3),
                         ("U", 0, 0, (("F", 0, 0), ("U", 0, 0))))
        self.assertEqual(explain(0, [((), 1, 2)], [((), "F")], 0),
                         ("F", 0, 0, ()))

    def test_wide_signal(self):
        signal = (tuple(range(2000)), 5, -7)
        result = explain(2000, [signal], [], 1 << 1999)
        self.assertEqual(result, ("P", 5, -7, (None,) * 1999 + (("P", 5, -7),)))
