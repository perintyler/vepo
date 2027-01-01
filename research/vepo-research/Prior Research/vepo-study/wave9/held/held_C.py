import itertools
import random
import unittest

from C import order, remap, restore


def expected_order(n, signals, rules):
    universe = set(range(n))
    assigned = set()
    result = []
    while assigned != universe:
        scores = []
        for bit in universe - assigned:
            before = assigned | {bit}
            after = universe - before
            remembered_rule_bits = set()
            opened_rule_rows = 0
            opened_signal_rows = 0
            for scope, _ in rules:
                past = before.intersection(scope)
                if past and after.intersection(scope):
                    opened_rule_rows += 1
                    remembered_rule_bits.update(past)
            for scope, _, _ in signals:
                if before.intersection(scope) and after.intersection(scope):
                    opened_signal_rows += 1
            scores.append((len(remembered_rule_bits) + opened_signal_rows,
                           opened_rule_rows + opened_signal_rows, bit))
        bit = min(scores)[2]
        result.append(bit)
        assigned.add(bit)
    return tuple(result)


def evaluation(mask, signals, rules):
    def selected(bit):
        return (mask // (2 ** bit)) % 2

    verdicts = ["P"]
    for scope, table in rules:
        index = sum(selected(bit) * (2 ** i) for i, bit in enumerate(scope))
        verdicts.append(table[index])
    active_rows = [row for row in signals if any(selected(bit) for bit in row[0])]
    return (max(verdicts, key="PUF".index),
            sum(cost for _, cost, _ in active_rows),
            sum(value for _, _, value in active_rows))


class HeldPermutationTests(unittest.TestCase):
    def check_order(self, n, signals, rules):
        original_signals = signals.copy()
        original_rules = rules.copy()
        actual = order(n, signals, rules)
        self.assertEqual(actual, expected_order(n, original_signals, original_rules))
        self.assertEqual((signals, rules), (original_signals, original_rules))

    def check_relabel(self, permutation, signals, rules):
        original_signals = signals.copy()
        original_rules = rules.copy()
        actual_signals, actual_rules = remap(permutation, signals, rules)
        self.assertIsInstance(actual_signals, list)
        self.assertIsInstance(actual_rules, list)
        self.assertEqual(actual_signals, [
            (tuple(permutation.index(bit) for bit in scope), cost, value)
            for scope, cost, value in original_signals
        ])
        self.assertEqual(actual_rules, [
            (tuple(permutation.index(bit) for bit in scope), table)
            for scope, table in original_rules
        ])
        self.assertEqual((signals, rules), (original_signals, original_rules))
        for choices in itertools.product((False, True), repeat=len(permutation)):
            new_mask = sum(2 ** i for i, chosen in enumerate(choices) if chosen)
            original_mask = sum(2 ** bit for bit, chosen in zip(permutation, choices) if chosen)
            self.assertEqual(restore(permutation, new_mask), original_mask)
            self.assertEqual(evaluation(new_mask, actual_signals, actual_rules),
                             evaluation(original_mask, original_signals, original_rules))

    def test_empty_and_ties(self):
        self.check_order(0, [((), 7, -1)], [((), "F")])
        self.check_relabel((), [((), 7, -1)], [((), "F")])
        self.check_order(6, [], [])
        self.check_order(
            6, [((3, 1, 0), 2, 4), ((2, 4), 0, 0), ((2, 4), 5, -1), ((), 123, 1)],
            [((3, 0, 2), "PPPPPPPP"), ((3, 0, 2), "PUFPPFFU"),
             ((4, 0), "UFPP"), ((5,), "PP"), ((), "U")],
        )

    def test_exhaustive_small_permutations(self):
        signals = [
            ((3, 1, 0), 9, -7), ((0, 2), 17, 31), ((3, 1, 0), 9, -7),
            ((), 112, 465), ((2,), 0, -300),
        ]
        rules = [((2, 1, 0), "PUPFFUUP"), ((3, 0), "UFPU"), ((), "U"),
                 ((0, 1, 2), "UFUFPUFP")]
        for permutation in itertools.permutations(range(4)):
            with self.subTest(permutation=permutation):
                self.check_relabel(permutation, signals, rules)

    def test_seeded_order_and_round_trip(self):
        rng = random.Random(181233)
        for n in range(7):
            for _ in range(25):
                scopes = [tuple(rng.sample(range(n), rng.randrange(n + 1)))
                          for _ in range(8)]
                signals = [(rng.choice(scopes), rng.randrange(20), rng.randrange(-9, 10))
                           for _ in range(rng.randrange(8))]
                rules = [(scope, "".join(rng.choices("PUF", k=1 << len(scope))))
                         for scope in rng.choices(scopes, k=rng.randrange(8))]
                with self.subTest(n=n, signals=signals, rules=rules):
                    self.check_order(n, signals, rules)
                    self.check_relabel(order(n, signals, rules), signals, rules)

    def test_sixty_choices_and_hundred_rows(self):
        rng = random.Random(621)
        n = 60
        signals = [(tuple(rng.sample(range(n), rng.randrange(2, 61))), 0, 0)
                   for _ in range(50)]
        rules = [(tuple(rng.sample(range(n), k)), "P" * 2**k)
                 for k in (rng.randrange(2, 7) for _ in range(50))]
        self.check_order(n, signals, rules)
        permutation = order(n, signals, rules)
        for original_bit in range(n):
            self.assertEqual(restore(permutation, 1 << permutation.index(original_bit)),
                             1 << original_bit)
