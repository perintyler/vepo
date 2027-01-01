import random
import unittest

from A import compile_graph


def worst(verdicts):
    return max(verdicts, key="PUF".index, default="P")


def rule_at(scope, table, mask):
    return table[sum(1 << j for j, bit in enumerate(scope) if mask & (1 << bit))]


def memory(cut, prefix, signals, rules):
    def is_open(scope):
        return any(bit < cut for bit in scope) and any(bit >= cut for bit in scope)

    rule_bits = sorted({bit for scope, _ in rules if is_open(scope)
                        for bit in scope if bit < cut})
    return (
        tuple(bool(prefix & (1 << bit)) for bit in rule_bits),
        tuple(any(prefix & (1 << bit) for bit in scope if bit < cut)
              for scope, _, _ in signals if is_open(scope)),
    )


class HeldGraphTests(unittest.TestCase):
    def check_graph(self, n, signals, rules):
        original_signals = signals.copy()
        original_rules = rules.copy()
        graph = compile_graph(n, signals, rules)
        self.assertEqual(graph, compile_graph(n, signals, rules))
        self.assertEqual((signals, rules), (original_signals, original_rules))
        self.assertIsInstance(graph, tuple)
        constant, layers = graph
        self.assertEqual(constant, worst(table[0] for scope, table in rules if not scope))
        self.assertIsInstance(layers, tuple)
        self.assertEqual(len(layers), n)
        prefixes = {0: 0}
        for bit, layer in enumerate(layers):
            self.assertIsInstance(layer, tuple)
            transitions = {}
            for edge in layer:
                self.assertIsInstance(edge, tuple)
                src, dst, choice, verdict, cost, value = edge
                for item in (src, dst, choice, cost, value):
                    self.assertIsInstance(item, int)
                self.assertGreaterEqual(src, 0)
                self.assertGreaterEqual(dst, 0)
                self.assertIn(choice, (0, 1))
                self.assertNotIn((src, choice), transitions)
                transitions[src, choice] = dst, verdict, cost, value
            self.assertEqual(set(transitions),
                             {(src, choice) for src in prefixes.values() for choice in (0, 1)})

            closing_rules = [(scope, table) for scope, table in rules
                             if scope and max(scope) == bit]
            closing_signals = [(scope, cost, value) for scope, cost, value in signals
                               if scope and max(scope) == bit]
            next_prefixes = {}
            state_by_memory = {}
            memory_by_state = {}
            for prefix, src in prefixes.items():
                for choice in (0, 1):
                    next_prefix = prefix | (choice << bit)
                    dst, verdict, cost, value = transitions[src, choice]
                    next_prefixes[next_prefix] = dst
                    active = [(c, v) for scope, c, v in closing_signals
                              if any(next_prefix & (1 << member) for member in scope)]
                    self.assertEqual((verdict, cost, value), (
                        worst(rule_at(scope, table, next_prefix)
                              for scope, table in closing_rules),
                        sum(c for c, _ in active),
                        sum(v for _, v in active),
                    ))
                    signature = memory(bit + 1, next_prefix, signals, rules)
                    self.assertEqual(state_by_memory.setdefault(signature, dst), dst)
                    self.assertEqual(memory_by_state.setdefault(dst, signature), signature)
            prefixes = next_prefixes
        self.assertEqual(set(prefixes.values()), {0})

    def test_empty_and_unsorted_overlapping_scopes(self):
        self.check_graph(0, [], [])
        self.check_graph(0, [((), 15, -233)], [((), "P"), ((), "F")])
        self.check_graph(6, [
            ((4, 0, 2), 8, -7), ((4, 0, 2), 19, 3),
            ((3, 1), 0, -12), ((), 999, 999), ((1,), 5, 101),
            ((5, 0), 0, 0),
        ], [
            ((), "U"), ((5, 1, 0), "PUFPPFFU"), ((3, 0, 2), "UPUFUPFP"),
            ((4, 2), "PPPP"), ((3, 0, 2), "PPPPPPPP"), ((0,), "FP"),
        ])

    def test_tiny_exhaustive_paths(self):
        rng = random.Random(76231)
        for n in range(6):
            scopes = [tuple(i for i in reversed(range(n)) if mask & (1 << i))
                      for mask in range(1 << n)]
            for scope in scopes:
                for _ in range(3):
                    signals = [(scope, 0, -1)]
                    signals += [(rng.choice(scopes), rng.randrange(10), rng.randrange(-8, 9))
                                for _ in range(5)]
                    rule_scopes = [scope] + rng.choices(scopes, k=4)
                    rules = [(row, "".join(rng.choices("PUF", k=1 << len(row))))
                             for row in rule_scopes]
                    with self.subTest(n=n, scope=scope, signals=signals, rules=rules):
                        self.check_graph(n, signals, rules)

    def test_narrow_2000_choices(self):
        n = 2000
        charge, reward = 10**40, -(10**55)
        scope = tuple(reversed(range(n)))
        constant, layers = compile_graph(n, [(scope, charge, reward)], [])
        self.assertEqual((constant, len(layers)), ("P", n))
        states = {0: False}
        for bit, layer in enumerate(layers):
            transitions = {(src, choice): (dst, verdict, cost, value)
                           for src, dst, choice, verdict, cost, value in layer}
            self.assertEqual(len(layer), 2 * len(states))
            self.assertEqual(set(transitions),
                             {(src, choice) for src in states for choice in (0, 1)})
            next_states = {}
            destinations_by_flag = {}
            for (src, choice), (dst, verdict, cost, value) in transitions.items():
                active = states[src] or bool(choice)
                self.assertGreaterEqual(dst, 0)
                if bit == n - 1:
                    self.assertEqual(dst, 0)
                    self.assertEqual((verdict, cost, value),
                                     ("P", charge, reward) if active else ("P", 0, 0))
                else:
                    self.assertEqual((verdict, cost, value), ("P", 0, 0))
                    self.assertEqual(next_states.setdefault(dst, active), active)
                    self.assertEqual(destinations_by_flag.setdefault(active, dst), dst)
            states = next_states
