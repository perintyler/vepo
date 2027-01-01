import unittest
from fractions import Fraction
from itertools import product

from chain_learner import Log, Opening, candidates, inspect, learn, loggers, verify


def read(f, a, b):
    def probe(batch):
        return tuple(bool((a if s == "A" else b) >> i & 1) for s, i in batch)
    return inspect(f, probe, budget=f.size + (f.size+2)//3)


class LearningTests(unittest.TestCase):
    def test_all_five(self):
        openings = list(candidates(5))
        self.assertEqual(len(openings), 5)
        for a, b in product(range(32), repeat=2):
            costs = {}
            for f in openings:
                log = read(f, a, b)
                costs[f] = log.reads
                cut, witness = verify(log)
                self.assertLessEqual(log.reads, 7)
                if b and a >= (b & -b):
                    i, j = witness
                    self.assertTrue(i >= j and a >> i & 1 and b >> j & 1)
                    self.assertIsNone(cut)
                else:
                    self.assertIsNone(witness)
                    for i in range(5):
                        h = int(i < cut)
                        self.assertTrue((log.seen[h] ^ log.marks[h]) >> i & 1)
            logs = [read(f, a, b) for f in loggers(5)]
            fit = learn(5, logs, max_scores=5)
            self.assertEqual((fit.mean, fit.opening), min((v, k) for k, v in costs.items()))

    def test_nine(self):
        rows = list(product((3, 28, 224), repeat=2))
        logs = [read(f, *t) for f in loggers(8) for t in rows]
        fit = learn(8, logs, max_scores=63)
        self.assertEqual((fit.opening, fit.mean), (Opening(8, 208, 7), Fraction(76, 9)))
        scores = [sum(read(f, *t).reads for t in rows) for f in candidates(8)]
        self.assertEqual(sorted(scores), [76, 77, 82, 83, 87, 89, 91])
        with self.assertRaises(ValueError):
            learn(8, logs, max_scores=62)

    def test_grid(self):
        for n, count in ((6, 1), (7, 28), (10, 45), (11, 9), (12, 1)):
            self.assertEqual(len(set(candidates(n))), count)
            logs = [read(f, 0, 0) for f in loggers(n)]
            self.assertEqual(learn(n, logs, max_scores=count).candidates, count)

    def test_malformed(self):
        base = loggers(8)[0]
        clean = read(base, 0, 0)
        for bad in (Log(base, (0, 0), (0, 0)), Log(base, clean.seen, (True, 0)),
                    Log(base, clean.seen, (256, 0)), Log(base, clean.seen, (0, 128))):
            with self.assertRaises(ValueError):
                verify(bad)
        for logs in ([clean], [read(Opening(8, 208, 7), 0, 0)], [read(loggers(6)[0], 1, 1)]):
            with self.assertRaises(ValueError):
                learn(8, logs, max_scores=100)
        for f in (Opening(8, 0, 0), Opening(8, 256, 7), Opening(8, True, 7), Opening(4, 1, 1)):
            with self.assertRaises(ValueError):
                inspect(f, self.fail, budget=20)
        with self.assertRaises(ValueError):
            inspect(base, self.fail, budget=10)
        with self.assertRaises(ValueError):
            inspect(base, lambda row: (1,)*len(row), budget=11)
