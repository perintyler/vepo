import unittest
from collections import Counter
from itertools import product

from trace_pair import compile_pair
from trace_plan import compile_traces


def down(word):
    result = {()}
    for x in word:
        result |= {s + (x,) for s in result}
    return result


class PairTests(unittest.TestCase):
    def test_all_cuts(self):
        words = [w for n in range(5) for w in product('ab', repeat=n)]
        for a, b in product(words, repeat=2):
            plan = compile_pair(a, b)
            truth = down(a) & down(b)
            least = {}
            for i, (lo, hi) in enumerate(plan.intervals):
                for j in range(len(b) + 1):
                    left = down(a[:i]) & down(b[:j])
                    right = down(a[i:]) & down(b[j:])
                    legal = truth == {u + v for u in left for v in right}
                    self.assertEqual(legal, lo <= j <= hi)
                    if legal:
                        least.setdefault(max(map(len, left)), (i, j))
            self.assertEqual(plan.cuts, tuple(least.values()))
            self.assertEqual(plan.stages, compile_traces((a, b)).stages)

    def test_legal_cuts_are_not_arbitrarily_composable(self):
        plan = compile_pair('a', 'aa')
        self.assertEqual(plan.intervals, ((0, 1), (1, 2)))
        self.assertEqual(plan.cuts, ((0, 0), (1, 1)))
        self.assertEqual(plan.stages, ((('a',),),))

    def test_repeats_and_unreachable_finishes(self):
        for a, b in [('aaaba', 'ba'), ('abba', 'baab'), ('abc', 'cba'),
                     ('', 'x'), ('ab' * 64, 'ba' * 64)]:
            self.assertEqual(compile_pair(a, b).stages, compile_traces([a, b]).stages)

    def test_compact_intervals_and_mixed_tokens(self):
        work = Counter()
        p = compile_pair(range(1000), range(-1000, 0), work=work)
        self.assertEqual(p.intervals, ((0, 1000),) * 1001)
        self.assertEqual(p.stages, ())
        self.assertEqual(work['finish_queries'], 4000)
        self.assertEqual(work['candidates'], 0)
        a, b = (None, 0, b'y'), (0, None, b'y')
        self.assertEqual(compile_pair(iter(a), iter(b)).stages, compile_traces([a, b]).stages)


if __name__ == '__main__':
    unittest.main()
