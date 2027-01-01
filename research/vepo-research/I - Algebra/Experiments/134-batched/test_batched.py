from itertools import product
import unittest

from batched import resolve
from probes import discover


class BatchTests(unittest.TestCase):
    def test_independent(self):
        result = resolve([1]*20, lambda batch: True)
        self.assertEqual((result.calls, len(result.components)), (1, 20))
        self.assertEqual(resolve([3, 4], lambda batch: True).calls, 12)
        self.assertEqual(resolve([], lambda batch: False).calls, 0)

    def test_hidden(self):
        def test(batch):
            hits = {i for i, j in batch if j == 1}
            return not ({0, 3} <= hits or {1, 3} <= hits)
        result = resolve([2]*4, test)
        self.assertEqual(result.components, ((0, 1, 3), (2,)))
        self.assertEqual(result.failures, 2)

    def test_end_to_end(self):
        winners = [x for x in product(range(2), repeat=5) if x[1]+x[3] <= 1]

        def choose(scores):
            return max(winners, key=lambda x: sum(row[a] for row, a in zip(scores, x)))
        z = discover([2]*5, choose, batched=True)
        self.assertEqual(z.blocks, ((0,), (1, 3), (2,), (4,)))
        self.assertEqual(discover([2]*5, choose).blocks, z.blocks)
        with self.assertRaises(ValueError):
            resolve([0], lambda batch: True)
