import unittest

from compiler import compile_graph


class CompileGraphTests(unittest.TestCase):
    def test_merging_and_closing_edges(self):
        signals = [((0, 1, 2), 4, 8), ((1, 0), 2, -3), ((1, 0), 3, 5),
                   ((), 999, 999)]
        rules = [((2, 0), "PUFP"), ((), "U"), ((), "P")]
        constant, layers = compile_graph(3, signals, rules)
        self.assertEqual(constant, "U")
        self.assertEqual(tuple(map(len, layers)), (2, 4, 6))
        self.assertEqual((constant, layers), compile_graph(3, signals, rules))
        edges = [{(edge[0], edge[2]): edge for edge in layer} for layer in layers]

        cut_two = []
        for mask in range(8):
            choices = [(mask >> i) & 1 for i in range(3)]
            state = 0
            for bit, choice in enumerate(choices):
                _, state, _, verdict, cost, value = edges[bit][state, choice]
                if bit == 0:
                    expected = ("P", 0, 0)
                elif bit == 1:
                    cut_two.append(state)
                    expected = ("P", 5, 2) if mask & 3 else ("P", 0, 0)
                else:
                    index = choices[2] + 2 * choices[0]
                    expected = ("PUFP"[index], 4, 8) if mask else ("P", 0, 0)
                    self.assertEqual(state, 0)
                self.assertEqual((verdict, cost, value), expected)

        self.assertEqual(cut_two[1], cut_two[3])
        self.assertEqual(len(set(cut_two[:3])), 3)

    def test_long_signal_has_two_states(self):
        constant, layers = compile_graph(2000, [(tuple(range(2000)), 1, 2)], [])
        self.assertEqual(constant, "P")
        self.assertEqual(len(layers), 2000)
        self.assertEqual(len(layers[0]), 2)
        self.assertTrue(all(len(layer) == 4 for layer in layers[1:]))
        self.assertTrue(all(edge[1] == 0 for edge in layers[-1]))

    def test_no_choices(self):
        self.assertEqual(compile_graph(0, [], [((), "U"), ((), "F")]), ("F", ()))
