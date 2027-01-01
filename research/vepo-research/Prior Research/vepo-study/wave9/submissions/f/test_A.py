import unittest
from A import compile_graph

class TestCompile(unittest.TestCase):
    def test_empty_and_singleton(self):
        g = compile_graph(2, [((0, 1), 3, 5)], [((1,), 'PF')])
        self.assertEqual(g[0], 'P')
        self.assertEqual(len(g[1]), 2)
        self.assertEqual({e[2] for e in g[1][0]}, {0, 1})
        self.assertEqual({e[3] for e in g[1][1]}, {'P', 'F'})

    def test_empty_rule(self):
        self.assertEqual(compile_graph(0, [], [((), 'U')]), ('U', ()))

if __name__ == '__main__':
    unittest.main()
