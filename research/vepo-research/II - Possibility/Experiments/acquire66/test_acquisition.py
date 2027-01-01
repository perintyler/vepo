import itertools
import math
import random
import unittest
from collections import Counter

from acquisition import Catalog, Planner
from batches import batches
from products import inclusion


class AcquisitionTests(unittest.TestCase):
    def test_after_answers(self):
        cat = Catalog({}, {"p": b"a", "q": b"b"}, {}, {"p": [0, 1], "q": [0, 1]})
        planner = Planner(cat, [("q", 1), ("p", 1)])
        batch = planner.plan(2, extra=1, failures=1)
        self.assertEqual(len(batch.keys), 2)
        self.assertEqual(batch.count, 1)
        for key in batch.keys:
            product = batch.recover(batch.identity, [key])
            self.assertEqual(product.worst, 1)
            self.assertEqual(product.volume, 2)
            self.assertEqual(product.encode(product.decode(1)), 1)
            self.assertEqual(set(cat.family.materialize(product.decode(1))), {key[0]})
        self.assertIsNone(batch.recover(batch.identity, []))
        self.assertIsNone(planner.plan(4, extra=1))
        self.assertIsNone(planner.plan(2, extra=2, failures=2))
        with self.assertRaises(ValueError):
            batch.recover("unrelated", batch.keys)
        for invalid in [[batch.keys[0]] * 2, [("q", 0)], [("p", True)], [(5, 1)]]:
            with self.assertRaises(ValueError):
                batch.recover(batch.identity, invalid)
        with self.assertRaises(ValueError):
            Planner(cat, [], expected=planner.identity)
        with self.assertRaises(ValueError):
            Planner(cat, [("q", 1)] * 2)
        with self.assertRaises(ValueError):
            planner.plan(0)

    def test_projection_can_remove_interaction(self):
        cat = Catalog({}, {"a": b"foo();\n", "b": b"fn foo() {}\n"}, {},
                      {"a": [0, 1], "b": [0, 1]})
        planner = Planner(cat, [])
        with self.assertRaisesRegex(ValueError, "interact"):
            planner.plan(1, extra=2)
        plan = planner.plan(1)
        self.assertEqual(plan.keys, ())
        self.assertEqual(plan.recover(plan.identity, []).decode(0), 0)

    def test_empty_and_paid_only(self):
        planner = Planner(Catalog({}, {}, {}, {}), [])
        batch = planner.plan(1, failures=2)
        self.assertEqual(batch.recover(batch.identity, []).volume, 1)
        self.assertIsNone(planner.plan(2))
        cat = Catalog({}, {"p": b"new"}, {}, {"p": [0, 1]})
        planner = Planner(cat, [("p", 0), ("p", 1)])
        self.assertIsNone(planner.plan(1, failures=1))
        batch = planner.plan(1, extra=1, failures=1)
        self.assertEqual(batch.recover(batch.identity, [("p", 1)]).decode(0), 1)

    def test_shared_contexts(self):
        work = Counter()
        best, volumes = inclusion([7, 3, 3], (((0, 1), (1, 2)), ((0, 2), (1, 2)),
                                             ((0, 4), (2, 1))),
                                  [[1, 1, 9], [0, 2], [0, 1]], 8, work)
        self.assertGreater(work["merged"], 0)
        self.assertEqual((best, volumes), (1, [[4, 4, 0], [4, 0], [4, 4]]))
        self.assertEqual(inclusion([1], [((0, 1),)], [[0]], 0, Counter()), (None, [[0]]))

    def test_random_labeled_purchases(self):
        rng = random.Random(6601)
        for _ in range(100):
            n = rng.randrange(1, 4)
            rows = [(sorted(rng.choices(range(3), k=rng.randrange(3))),
                     sorted(rng.choices(range(3), k=rng.randrange(1, 3)))) for _ in range(n)]
            target, budget, failures = rng.randrange(1, 14), rng.randrange(5), rng.randrange(3)
            keys = [(p, j) for p, (_, prices) in enumerate(rows) for j in range(len(prices))]
            caps = [v for v in itertools.product(range(3), repeat=n) if sum(v) <= budget]

            def wins(live):
                def size(p, c):
                    free, paid = rows[p]
                    return (sum(x <= c for x in free)
                            + sum(s == p and paid[j] <= c for s, j in live))

                return any(math.prod(size(p, c) for p, c in enumerate(prices)) >= target
                           for prices in caps)

            feasible = []
            prefixes = set()
            for mask in range(1 << len(keys)):
                chosen = {k for i, k in enumerate(keys) if mask >> i & 1}
                losses = itertools.combinations(chosen, min(failures, len(chosen)))
                if all(wins(chosen - set(loss)) for loss in losses):
                    feasible.append(len(chosen))
                    counts = tuple(sum(s == p for s, j in chosen) for p in range(n))
                    if all(j < counts[p] for p, j in chosen):
                        prefixes.add(counts)
            result, count = batches(rows, budget, target, failures, Counter())
            self.assertEqual(count, len(prefixes))
            if feasible:
                self.assertIn(result, prefixes)
                self.assertEqual(sum(result), min(feasible))
            else:
                self.assertIsNone(result)
