import unittest
from collections import Counter
from itertools import combinations, product

from trace_plan import compile_traces


def down(word):
    return {v for n in range(len(word) + 1) for v in combinations(word, n)}


def common(words):
    return set.intersection(*(down(w) for w in words))


def valid_heights(language):
    longest = max(language, key=len)
    ranks = []
    for i in range(len(longest) + 1):
        a = [x for x in language if x + longest[i:] in language]
        b = [x for x in language if longest[:i] + x in language]
        if {x + y for x in a for y in b} == language:
            ranks.append(len(longest) - i)
    return tuple(ranks)


class TraceTests(unittest.TestCase):
    def test_oracle(self):
        base = [w for n in range(4) for w in product('ab', repeat=n)]
        for k in (1, 2, 3):
            for words in combinations(base, k):
                plan = compile_traces(words)
                truth = common(words)
                replay = {sum(p, ()) for p in product(*plan.stages)}
                self.assertEqual(common(replay), truth)
                self.assertEqual(plan.heights, valid_heights(truth))
                for req in base:
                    trace = plan.avoids(req)
                    self.assertEqual(trace is None, req in truth)
                    if trace is not None:
                        self.assertIn(trace, replay)
                        self.assertNotIn(req, down(trace))

    def test_independent_stages(self):
        original = ['abbc', 'abbac', 'bacb']
        plan = compile_traces(original)
        self.assertEqual(plan.heights, (2, 1, 0))
        self.assertEqual(len(plan.stages), 2)
        self.assertIsNone(plan.avoids('ac'))
        self.assertIsNotNone(plan.avoids('ca'))
        # Independent recombinations need not be original runs.
        replay = {''.join(sum(p, ())) for p in product(*plan.stages)}
        self.assertTrue(replay - set(original))

    def test_missing_edges_and_repeats(self):
        self.assertEqual(compile_traces(['ab', 'ba']).heights, (1, 0))
        self.assertEqual(compile_traces(['abccdab', 'baccdba']).heights, (5, 0))
        plan = compile_traces(['aaa', 'aaa'])
        self.assertEqual(plan.heights, (3, 2, 1, 0))
        self.assertIsNone(plan.avoids('aaa'))
        self.assertEqual(plan.avoids('aaaa'), tuple('aaa'))

    def test_unit_and_limits(self):
        p = compile_traces(['xy', ''], max_edges=0)
        self.assertEqual(p.stages, ())
        self.assertEqual(p.avoids('x'), ())
        self.assertIsNone(p.avoids(''))
        with self.assertRaises(ValueError):
            compile_traces([])
        with self.assertRaises(OverflowError):
            compile_traces(['abc'], max_states=3)
        with self.assertRaises(OverflowError):
            compile_traces(['abc'], max_edges=5)
        work = Counter()
        for _ in range(2):
            compile_traces(['abc'], max_states=4, max_edges=6, work=work)
        self.assertEqual((work['raw'], work['raw_edges']), (8, 12))


if __name__ == '__main__':
    unittest.main()
