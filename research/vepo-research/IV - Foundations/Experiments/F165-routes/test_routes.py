from itertools import product
import unittest

from reads import Source
from routes import Choice, Schedule, Stage, inspect_tree, plan, run


FORK = (Stage(-1, 8), Stage(0, 2), Stage(1, 7), Stage(2, 2), Stage(2, 2))


def fixed(stages, labels):
    price = 0
    for i, stage in enumerate(stages):
        width = 1 if i == 0 else stages[stage.parent].outputs
        j = stage.parent
        while j >= 0 and labels[j] < labels[i]:
            j = stages[j].parent
            width = min(width, 1 if j < 0 else stages[j].outputs)
        price += stage.price * width
    return price


class Routes(unittest.TestCase):
    def test_fork(self):
        self.assertEqual(plan(FORK, 2), Schedule((1, 2, 1, 2, 2), 8))
        for pair in ((2, 6), (4, 4)):
            tables = ((7,), (0,) * 7 + (1,), pair, (0, 1, 0, 0, 1, 0, 1),
                      (1, 1, 0, 0, 0, 0, 0))
            result = run(FORK, 2, 8, lambda req: {k: tables[k[0]][k[1]] for k in req})
            self.assertEqual(result.spent, 4 + 2 * len(set(pair)))
            self.assertEqual(result.states, (7, 1, pair[1], 1, 0))
            self.assertEqual(result.batches[0], ((0, 0), (2, 0), (2, 1)))
            for j in (3, 4):
                self.assertEqual({x for i, x in result.batches[1] if i == j}, set(pair))

    def test_weighted_enumeration(self):
        for parents in ((-1, 0, 1, 2, 3), (-1, 0, 1, 2, 2), (-1, 0, 0, 2, 1)):
            for sizes in product((2, 5), repeat=4):
                stages = tuple(Stage(p, m, c) for p, m, c in
                               zip(parents, sizes + (2,), (2, 4, 1, 3, 5)))
                for rounds in (1, 2, 3):
                    result = plan(stages, rounds)
                    brute = min(fixed(stages, r)
                                for r in product(range(1, rounds + 1), repeat=5))
                    self.assertEqual(result.maximum, brute)
                    self.assertEqual(fixed(stages, result.labels), brute)

    def test_chain_and_hedge_benchmark(self):
        chain = tuple(Stage(i - 1, m) for i, m in enumerate((2, 100, 2, 100, 2)))
        self.assertEqual([plan(chain, k).maximum for k in (1, 2, 5)], [205, 8, 5])
        binary = tuple(Stage(p, 2, 2 if i == 1 else 1)
                       for i, p in enumerate((-1, 0, 1, 2, 3, 1, 5, 6)))
        self.assertEqual(plan(binary, 3).maximum, 13)

    def test_serial(self):
        stages = (Stage(-1, 2), Stage(0, 2), Stage(1, 2), Stage(1, 2))
        for bits in product((0, 1), repeat=7):
            a = bits[0]
            b = bits[1 + a]
            for k in (1, 2, 3):
                trace = run(stages, k, 7, lambda batch: {
                    (i, x): bits[2*i - 1 + x if i else 0] for i, x in batch})
                self.assertEqual(trace.states, (a, b, bits[3 + b], bits[5 + b]))
                self.assertLessEqual(len(trace.batches), k)

    def test_refuse(self):
        for stages in ((), [Stage(-1, 2)], (Stage(-1, True),), (Stage(0, 2),),
                       (Stage(-1, 2), Stage(1, 3)), (Stage(-1, 2, 0),)):
            with self.assertRaises(ValueError):
                plan(stages, 1)
        with self.assertRaises(ValueError):
            run(FORK, 2, 7, self.fail)
        for reply in ({}, {(0, 0): True}, {(0, 0): 8}, {(False, 0): 0},
                      {(0, 0): 1, (1, 0): 2}):
            with self.assertRaises(ValueError):
                run(FORK[:1], 1, 1, lambda batch: reply)

    def test_named_targets(self):
        stages = (Stage(-1, 2), Stage(0, 2))
        a = Choice(Source("a"*64, "a.py"), 0, 1)
        b = Choice(Source("b"*64, "a.py"), 1, 0)
        seen = []

        def read(delta, names):
            seen.append((delta, names))
            return {"a.py": True}

        result = inspect_tree(stages, ((a,), (a, b)), 1, 3, read)
        self.assertEqual(result.states, (1, 0))
        self.assertEqual(seen, [(c*64, ("a.py",)) for c in "ab"])
        for bad in (Choice(Source("a"*64, "../a.py"), 0, 1),
                    Choice(Source("main", "a.py"), 0, 1), Choice(a.source, 0, 2)):
            with self.assertRaises(ValueError):
                inspect_tree(stages, ((a,), (bad, b)), 2, 2, self.fail)
        for reply in ({}, {"a.py": 1}, {"b.py": True}):
            with self.assertRaises(ValueError):
                inspect_tree(stages, ((a,), (a, b)), 1, 3, lambda d, p: reply)
