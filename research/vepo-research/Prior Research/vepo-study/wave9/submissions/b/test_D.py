import unittest

from D import explain


def evaluate(signals, rules, mask):
    verdicts = "PUF"
    severity = 0
    for scope, table in rules:
        index = sum(
            ((mask >> bit) & 1) << position
            for position, bit in enumerate(scope)
        )
        severity = max(severity, verdicts.index(table[index]))
    active = [
        (cost, value)
        for scope, cost, value in signals
        if any(mask & (1 << bit) for bit in scope)
    ]
    return verdicts[severity], sum(cost for cost, _ in active), sum(
        value for _, value in active
    )


class ExplainTests(unittest.TestCase):
    def test_empty_mask_and_empty_scopes(self):
        self.assertEqual(explain(0, [((), 1, -2)], [((), "F")], 0), ("F", 0, 0, ()))
        self.assertEqual(
            explain(3, [((0, 2), 9, 4)], [((), "U")], 0),
            ("U", 0, 0, (None, None, None)),
        )

    def test_repairs_and_worsening(self):
        signals = [((0,), 3, -5), ((0,), 2, 1), ((1, 0), 8, 7)]
        self.assertEqual(
            explain(3, signals, [((1, 0), "PPUF")], 3),
            ("F", 13, 3, (("P", 5, -4), ("U", 0, 0), None)),
        )
        self.assertEqual(
            explain(2, signals, [((1, 0), "PFUP")], 3),
            ("P", 13, 3, (("F", 5, -4), ("U", 0, 0))),
        )

    def test_all_masks_against_independent_evaluation(self):
        signals = [
            ((4, 0, 2), 2, -3),
            ((4, 0, 2), 2, -3),
            ((3, 1), 8, 7),
            ((2,), 0, 4),
            ((), 5, 2),
        ]
        rules = [
            ((3, 0, 1), "PFPPUFPF"),
            ((2, 0), "PPUF"),
            ((4,), "UP"),
        ]
        for mask in range(32):
            for rows in (rules, rules + [((), "U")], rules + [((), "F")]):
                with self.subTest(mask=mask, rules=rows):
                    verdict, cost, value = evaluate(signals, rows, mask)
                    lost = []
                    for bit in range(5):
                        if mask & (1 << bit):
                            after, new_cost, new_value = evaluate(
                                signals, rows, mask ^ (1 << bit)
                            )
                            lost.append((after, cost - new_cost, value - new_value))
                        else:
                            lost.append(None)
                    self.assertEqual(
                        explain(5, signals, rows, mask),
                        (verdict, cost, value, tuple(lost)),
                    )

    def test_wide_signal_with_huge_values(self):
        n = 2000
        huge = 1 << 2500
        signals = [(tuple(range(n)), huge, -huge)]
        verdict, cost, value, lost = explain(n, signals, [], 1 << (n - 1))
        self.assertEqual((verdict, cost, value), ("P", huge, -huge))
        self.assertEqual(lost, (None,) * (n - 1) + (("P", huge, -huge),))
        self.assertEqual(
            explain(n, signals, [], (1 << n) - 1)[3], (("P", 0, 0),) * n
        )
