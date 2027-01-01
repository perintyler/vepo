import unittest
from collections import Counter
from itertools import product

from trace_verify import index_paths


def paths(words):
    graph = [[]]
    final = Counter()
    for w in words:
        i = 0
        for x in w:
            graph[i].append((x, len(graph), 1))
            i = len(graph)
            graph.append([])
        final[i] += 1
    return index_paths(graph, {0: 1}, final)


class VerifyTests(unittest.TestCase):
    def test_fibers(self):
        for a, b, c in product(range(4), repeat=3):
            if a + b + c == 0:
                continue
            source = paths(['x'] * a + ['xab'] * b + ['xabab'] * c)
            result, left = source.divide(['', 'ab'])
            self.assertEqual(result, 'yes' if a + c == b else 'no')
            if left:
                self.assertEqual(left.count('x'), a)
                self.assertEqual(left.count('xab'), c)
                self.assertEqual(left.mass, b)

    def test_same_obstruction_different_answers(self):
        for words in (['', 'a', 'aa', 'aaa'], ['', 'aaa']):
            self.assertEqual(paths(words).divide(['', 'a']), ('unknown', None))
        self.assertEqual(paths(['', 'a', 'aaa']).divide(['', 'a']), ('no', None))

    def test_repeated_steps_and_multiplicity(self):
        source = paths(['xa', 'xaa', 'xaa', 'xaaa'])
        for _ in range(2):
            result, source = source.divide(['', 'a'])
            self.assertEqual(result, 'yes')
        self.assertEqual(source.count('xa'), 1)
        self.assertEqual(source.mass, 1)
        self.assertEqual(source.divide(['xa'])[1].count(''), 1)

    def test_suffixes(self):
        base = paths(['xu', 'xvu', 'yu', 'yvu'])
        self.assertEqual(base.divide(['u', 'vu'])[0], 'yes')
        self.assertEqual(base.divide(['v', 'u'])[0], 'no')
        self.assertEqual(base.divide(['v'])[0], 'no')
        self.assertEqual(paths(['ax', 'by']).divide(['x', 'y'])[0], 'no')
        left = paths(['ax', 'ay', 'bx', 'by']).divide(['x', 'y'])[1]
        self.assertEqual(left.divide(['a', 'b'])[1].count(''), 1)

    def test_weighted_and_limits(self):
        graph = [[('x', 1, 4), ('x', 1, 3)], []]
        p = index_paths(graph, {0: 2}, {1: 5})
        self.assertEqual(p.count('x'), 70)
        with self.assertRaises(ValueError):
            p.divide(['x', 'x'])
        with self.assertRaises(ValueError):
            index_paths([[('x', 0, 1)]], {0: 1}, {0: 1})
        with self.assertRaises(OverflowError):
            index_paths(graph, {0: 1}, {1: 1}, max_pairs=1)
        with self.assertRaises(OverflowError):
            index_paths(graph, {0: 1}, {1: 1}, max_steps=1)


if __name__ == '__main__':
    unittest.main()
