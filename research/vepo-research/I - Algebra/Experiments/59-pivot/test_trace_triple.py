import unittest
from collections import Counter
from itertools import product

from trace_plan import compile_traces
from trace_triple import compile_triple


def down(word):
    result = {()}
    for x in word:
        result |= {w + (x,) for w in result}
    return result


def common(words):
    return set.intersection(*(down(w) for w in words))


class TripleTests(unittest.TestCase):
    def test_literal_cuts(self):
        alphabet = [w for n in range(3) for w in product('ab', repeat=n)]
        for words in product(alphabet, repeat=3):
            plan = compile_triple(*words)
            expected = common(words)
            least = {}
            for cut in product(*(range(len(w) + 1) for w in words)):
                left = common(w[:i] for w, i in zip(words, cut))
                right = common(w[i:] for w, i in zip(words, cut))
                legal = {x + y for x in left for y in right} == expected
                self.assertEqual(plan.legal(cut), legal)
                if legal:
                    least.setdefault(max(map(len, left)), cut)
            self.assertEqual(plan.cuts, tuple(least.values()))
            self.assertEqual(plan.stages, compile_traces(words).stages)

    def test_arity_barrier(self):
        # A two-symbol encoding has one weak descent per block boundary.
        words = [''.join(w) for n in range(4) for w in product('01', repeat=n)]

        def encode(w):
            return ''.join('02' if x == '0' else '13' for x in w)

        for a, b in product(words, repeat=2):
            longest = max(map(len, common((a, b))))
            x, y = encode(a), encode(b)
            for k in range(1, min(len(a), len(b)) + 2):
                z = '0123' * (k - 1)
                p = compile_triple(x + 'dc', 'd' + y + 'c', 'd' + z + 'c' + x)
                self.assertEqual(len(p.stages) == 2, longest < k)
                self.assertEqual(p.legal((len(x) + 1, len(y) + 1, len(z) + 1)), longest < k)

    def test_caps_and_bounds(self):
        p = compile_triple('ab', '', 'ab', max_cells=0)
        self.assertEqual(p.stages, ())
        self.assertTrue(p.legal([1, 0, 2]))
        for cut in [(0, 0), (3, 0, 0), (-1, 0, 0), (1.0, 0, 1)]:
            with self.assertRaises(ValueError):
                p.legal(cut)
        with self.assertRaises(OverflowError):
            compile_triple('a', 'a', 'a', max_cells=11)
        c = Counter()
        p = compile_triple('a', 'a', 'a', max_cells=12, work=c)
        self.assertEqual(c['cells'], 12)
        self.assertEqual(p.cuts, ((0, 0, 0), (1, 1, 1)))

    def test_three_way_constraints(self):
        words = ['abbc', 'abbac', 'bacb']
        p = compile_triple(*words)
        self.assertEqual(len(p.stages), 2)
        self.assertEqual(p.stages, compile_traces(words).stages)
        self.assertTrue(all(p.legal(cut) for cut in p.cuts))


if __name__ == '__main__':
    unittest.main()
