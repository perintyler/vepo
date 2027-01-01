from itertools import product
import unittest

from proof_waves import Batch, Proposal, Wave, compile_waves, verify_batch
from row_hint import Answer, encode


def brute(sets, cap):
    best = None
    for mask in range(1 << (len(sets) - 1)):
        cuts = [0] + [i for i in range(1, len(sets)) if mask >> (i - 1) & 1] + [len(sets)]
        for a, b in zip(cuts, cuts[1:]):
            before = set().union(*sets[:a])
            after = set().union(*sets[b:])
            if len((before & after).union(*sets[a:b])) > cap:
                break
        else:
            if best is None or len(cuts) - 1 < best:
                best = len(cuts) - 1
    return best


class Checks(unittest.TestCase):
    def test_cuts(self):
        options = [set(), {0}, {1}, {0, 1}]
        self.assertEqual(compile_waves([], 0), ())
        for sets in product(options, repeat=4):
            for cap in range(3):
                result = compile_waves(sets, cap)
                self.assertEqual(brute(sets, cap), None if result is None else len(result))
        self.assertIsNone(compile_waves([{1}, {2}, {1}], 1))

    def test_cache(self):
        g = {0: (1,), 1: (2,), 2: (3,)}
        queries = [((i, i+1), (1, 1)) for i in (0, 1, 0, 2)]
        plans = [Proposal(encode(t, {t[0]: g[t[0]]}), frozenset(t[:1])) for t, _ in queries]
        seen = []

        def read(v):
            self.assertNotIn(v, seen)
            seen.append(v)
            return g[v]

        result = verify_batch(queries, plans, read, capacity=2)
        expected = tuple(Answer((a,), None, b) for (a, b), _ in queries)
        self.assertEqual(result, Batch(expected, (Wave(0, 3, 2), Wave(3, 4, 1)), 3))
        self.assertEqual(seen, [0, 1, 2])
        self.assertIsNone(verify_batch(queries, plans, self.fail, capacity=1))
        self.assertIsNone(verify_batch(queries, plans[::-1], self.fail, capacity=2))
        self.assertIsNone(verify_batch(queries, plans[:-1], self.fail, capacity=2))
        extra = Proposal(plans[0].frame, frozenset({0, 3}))
        self.assertIsNone(verify_batch(queries[:1], [extra], g.__getitem__, capacity=2))
        with self.assertRaises(KeyError):
            verify_batch(queries, plans, {}.__getitem__, capacity=2)


if __name__ == '__main__':
    unittest.main()
