import random
import unittest

from D import explain


def evaluate(signals, rules, selected):
    active = [(cost, value) for scope, cost, value in signals
              if selected.intersection(scope)]
    verdicts = [table[sum(2**position for position, bit in enumerate(scope)
                          if bit in selected)]
                for scope, table in rules]
    return ("F" if "F" in verdicts else "U" if "U" in verdicts else "P",
            sum(cost for cost, _ in active), sum(value for _, value in active))


def evaluate_removals(n, signals, rules, mask):
    chosen = {bit for bit in range(n) if mask & (1 << bit)}
    verdict, cost, value = evaluate(signals, rules, chosen)
    lost = []
    for bit in range(n):
        if bit not in chosen:
            lost.append(None)
            continue
        after, remaining_cost, remaining_value = evaluate(signals, rules, chosen - {bit})
        lost.append((after, cost - remaining_cost, value - remaining_value))
    return verdict, cost, value, tuple(lost)


class HeldExplain(unittest.TestCase):
    def test_empty_constant_rows_and_unselected(self):
        self.assertEqual(explain(0, [((), 100, -7)], [((), "U"), ((), "P")], 0),
                         ("U", 0, 0, ()))
        self.assertEqual(explain(4, [((3, 1), 0, -5)],
                                 [((), "F"), ((1, 2), "PUUF")], 0),
                         ("F", 0, 0, (None,) * 4))
        self.assertEqual(explain(2, [((0,), 4, -8)], [((), "F")], 1),
                         ("F", 4, -8, (("F", 4, -8), None)))

    def test_higher_order_repairs_with_mixed_verdicts(self):
        # Both three-bit rules fail. Removing 4 fixes both, removing 0 fixes
        # only one, and removing 2 fixes both but activates uncertainty.
        rules = [((4, 0, 2), "PPPPPPPF"), ((2, 4, 1), "PPPPPPPF"),
                 ((4, 2, 0), "PPPPPUPP")]
        signals = [((4, 3), 6, -7), ((0, 1, 2), 8, 20),
                   ((2,), 5, -12), ((2,), 5, -12), ((), 22, 50)]
        mask = (1 << 4) | (1 << 2) | (1 << 1) | 1
        self.assertEqual(explain(5, signals, rules, mask),
                         ("F", 24, -11,
                          (("F", 0, 0), ("F", 0, 0), ("U", 10, -24), None,
                           ("P", 6, -7))))

    def test_one_removal_can_cause_a_failure(self):
        signals = [((1, 0), 7, -3)]
        rules = [((1, 0), "PUFP")]
        self.assertEqual(explain(2, signals, rules, 3),
                         ("P", 7, -3, (("U", 0, 0), ("F", 0, 0))))

    def test_exhaustive_small_masks(self):
        rng = random.Random(417010)
        for n in range(7):
            for trial in range(35):
                def scope():
                    return tuple(rng.sample(range(n), rng.randrange(n + 1)))

                signals = [(scope(), rng.randrange(6), rng.randrange(-8, 9))
                           for _ in range(rng.randrange(9))]
                if signals and trial % 2 == 0:
                    signals.append(signals[0])
                rules = []
                for _ in range(rng.randrange(7)):
                    # Favor nonempty scopes when present so constants do not
                    # hide the verdict of most removals in these cases.
                    members = () if n == 0 or trial % 9 == 0 else tuple(
                        rng.sample(range(n), rng.randrange(1, n + 1)))
                    table = "".join(rng.choices("PPPPUF", k=2**len(members)))
                    rules.append((members, table))
                for mask in range(1 << n):
                    with self.subTest(n=n, trial=trial, mask=mask):
                        self.assertEqual(explain(n, signals, rules, mask),
                                         evaluate_removals(n, signals, rules, mask))

    def test_large_wide_signals_and_high_bit_removals(self):
        n = 2000
        shared = tuple(reversed(range(n)))
        amount = 10**100
        signals = [(shared, amount, -amount), (shared, 2, 3),
                   ((1499,), 7, -11), ((1999,), 8, 13)]
        rules = [((1999, 1499, 0), "PPPPPUPF")]
        mask = (1 << n) - 1
        expected = [("F", 0, 0)] * n
        expected[0] = ("P", 0, 0)
        expected[1499] = ("U", 7, -11)
        expected[1999] = ("P", 8, 13)
        self.assertEqual(explain(n, signals, rules, mask),
                         ("F", amount + 17, -amount + 5, tuple(expected)))
        expected = [None] * n
        expected[1999] = ("P", amount + 10, -amount + 16)
        self.assertEqual(explain(n, signals, rules, 1 << 1999),
                         ("P", amount + 10, -amount + 16, tuple(expected)))
