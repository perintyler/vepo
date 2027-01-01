import unittest

from A import compile_graph


class CompileGraphTests(unittest.TestCase):
    def test_empty_graph_and_constant_verdict(self):
        self.assertEqual(compile_graph(0, [((), 3, 4)], []), ("P", ()))
        self.assertEqual(
            compile_graph(0, [], [((), "U"), ((), "F"), ((), "P")]),
            ("F", ()),
        )

    def test_edges_and_exact_prefix_equivalence(self):
        n = 5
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
            ((), "U"),
        ]
        graph = compile_graph(n, signals, rules)
        self.assertEqual(graph, compile_graph(n, signals, rules))
        constant, layers = graph
        self.assertEqual(constant, "U")
        self.assertIsInstance(layers, tuple)
        self.assertEqual(len(layers), n)
        prefixes = {0: 0}
        for bit, layer in enumerate(layers):
            self.assertIsInstance(layer, tuple)
            by_choice = {(edge[0], edge[2]): edge for edge in layer}
            self.assertEqual(len(by_choice), len(layer))
            self.assertEqual(
                by_choice.keys(),
                {(state, choice) for state in prefixes.values() for choice in (0, 1)},
            )
            next_prefixes = {}
            signature_states = {}
            state_signatures = {}
            for prefix, src in prefixes.items():
                for choice in (0, 1):
                    mask = prefix | (choice << bit)
                    _, dst, _, verdict, cost, value = by_choice[src, choice]
                    verdicts = "PUF"
                    expected_verdict = 0
                    for scope, table in rules:
                        if scope and max(scope) == bit:
                            index = sum(
                                ((mask >> member) & 1) << position
                                for position, member in enumerate(scope)
                            )
                            expected_verdict = max(
                                expected_verdict, verdicts.index(table[index])
                            )
                    closing = [
                        (cost, value)
                        for scope, cost, value in signals
                        if scope and max(scope) == bit
                        and any(mask & (1 << member) for member in scope)
                    ]
                    self.assertEqual(
                        (verdict, cost, value),
                        (verdicts[expected_verdict],
                         sum(cost for cost, _ in closing),
                         sum(value for _, value in closing)),
                    )
                    open_rule_bits = {
                        member
                        for scope, _ in rules
                        if scope and min(scope) <= bit < max(scope)
                        for member in scope
                        if member <= bit
                    }
                    signature = (
                        tuple((mask >> member) & 1 for member in sorted(open_rule_bits)),
                        tuple(
                            any(mask & (1 << member) for member in scope)
                            for scope, _, _ in signals
                            if scope and min(scope) <= bit < max(scope)
                        ),
                    )
                    self.assertGreaterEqual(dst, 0)
                    self.assertEqual(signature_states.setdefault(signature, dst), dst)
                    self.assertEqual(state_signatures.setdefault(dst, signature), signature)
                    next_prefixes[mask] = dst
            prefixes = next_prefixes
        self.assertEqual(set(prefixes.values()), {0})

    def test_wide_signal_has_two_open_states(self):
        n = 2000
        verdict, layers = compile_graph(n, [(tuple(range(n)), 11, -5)], [])
        self.assertEqual(verdict, "P")
        self.assertEqual(len(layers), n)
        self.assertEqual([len(layer) for layer in layers], [2] + [4] * (n - 1))
        self.assertEqual(
            sorted((dst, cost, value) for _, dst, _, _, cost, value in layers[-1]),
            [(0, 0, 0)] + [(0, 11, -5)] * 3,
        )
