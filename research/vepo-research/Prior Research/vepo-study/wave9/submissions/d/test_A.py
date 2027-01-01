import unittest

from A import compile_graph


class CompileGraphTests(unittest.TestCase):
    def test_empty_choices(self):
        self.assertEqual(compile_graph(0, [((), 3, 2)], []), ("P", ()))
        rules = [((), "U"), ((), "F"), ((), "P")]
        self.assertEqual(compile_graph(0, [], rules), ("F", ()))

    def test_emissions_and_exact_cut_equivalence(self):
        signals = [
            ((), 500, 500),
            ((4, 0, 2), 8, -5),
            ((4, 0, 2), 2, 4),
            ((1, 3), 4, 3),
            ((2,), 5, -1),
        ]
        rules = [
            ((), "U"),
            ((2, 0), "PFUP"),
            ((4, 3, 1), "PUPFFUPP"),
            ((2,), "UF"),
        ]
        constant, layers = compile_graph(5, signals, rules)
        self.assertEqual((constant, len(layers)), ("U", 5))
        self.assertEqual(compile_graph(5, signals, rules), (constant, layers))
        prefixes = {0: 0}

        for bit, layer in enumerate(layers):
            edges = {(src, choice): (dst, verdict, cost, value)
                     for src, dst, choice, verdict, cost, value in layer}
            expected_keys = {(src, choice) for src in prefixes.values()
                             for choice in (0, 1)}
            self.assertEqual(len(edges), len(layer))
            self.assertEqual(edges.keys(), expected_keys)

            next_prefixes = {}
            ids_by_signature = {}
            for prefix, src in prefixes.items():
                for choice in (0, 1):
                    mask = prefix | (choice << bit)
                    dst, verdict, cost, value = edges[src, choice]
                    active = [
                        (charge, reward)
                        for scope, charge, reward in signals
                        if scope and max(scope) == bit
                        and any(mask >> member & 1 for member in scope)
                    ]
                    verdicts = ["P"]
                    for scope, table in rules:
                        if scope and max(scope) == bit:
                            index = sum((mask >> member & 1) << offset
                                        for offset, member in enumerate(scope))
                            verdicts.append(table[index])
                    self.assertEqual(verdict, max(verdicts, key="PUF".index))
                    self.assertEqual(cost, sum(charge for charge, _ in active))
                    self.assertEqual(value, sum(reward for _, reward in active))

                    live_members = sorted({
                        member for scope, _ in rules
                        if scope and min(scope) <= bit < max(scope)
                        for member in scope if member <= bit
                    })
                    signature = (
                        tuple(mask >> member & 1 for member in live_members),
                        tuple(any(mask >> member & 1 for member in scope)
                              for scope, _, _ in signals
                              if scope and min(scope) <= bit < max(scope)),
                    )
                    self.assertEqual(ids_by_signature.setdefault(signature, dst), dst)
                    self.assertGreaterEqual(dst, 0)
                    next_prefixes[mask] = dst

            self.assertEqual(len(set(ids_by_signature.values())), len(ids_by_signature))
            prefixes = next_prefixes
        self.assertEqual(set(prefixes.values()), {0})

    def test_long_signal_keeps_two_states(self):
        n = 2000
        constant, layers = compile_graph(n, [(tuple(range(n)), 11, -4)], [])
        self.assertEqual(constant, "P")
        self.assertEqual(len(layers), n)
        self.assertEqual(len(layers[0]), 2)
        self.assertTrue(all(len(layer) == 4 for layer in layers[1:]))
        self.assertEqual({edge[1] for edge in layers[-1]}, {0})
        self.assertCountEqual(
            [(edge[4], edge[5]) for edge in layers[-1]],
            [(0, 0), (11, -4), (11, -4), (11, -4)],
        )
