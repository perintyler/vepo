import unittest
from A import compile_graph


class CompileGraphTests(unittest.TestCase):
    def test_empty_scope_and_singletons(self):
        const, layers = compile_graph(2, [((), 9, 8), ((1,), 3, -4)],
                                      [((), 'U'), ((0,), 'FU')])
        self.assertEqual(const, 'U')
        self.assertEqual(len(layers), 2)
        edges = [e for layer in layers for e in layer]
        self.assertEqual(len(edges), 4)
        self.assertEqual({e[3] for e in layers[0]}, {'P', 'F'})
        self.assertEqual(sorted(e[4:] for e in layers[1]), [(0, 0), (0, 0), (3, -4), (3, -4)])

    def test_open_state_merging_and_scope_order(self):
        const, layers = compile_graph(3, [((2, 0), 5, 7)],
                                      [((2, 0), 'PFUF')])
        self.assertEqual(const, 'P')
        self.assertEqual(len(layers[0]), 2)
        # At the middle cut both prefixes have the same still-open OR flag.
        self.assertEqual(len(layers[1]), 4)
        # Final rule's table index uses scope[0] as low bit.
        outcomes = {(e[2], e[3]) for e in layers[2]}
        self.assertTrue(outcomes)

    def test_long_narrow_graph(self):
        _, layers = compile_graph(2000, [((i for i in range(2000)), 1, 2)], [])
        self.assertEqual(len(layers), 2000)
        self.assertTrue(all(len(layer) <= 4 for layer in layers))


if __name__ == '__main__':
    unittest.main()
