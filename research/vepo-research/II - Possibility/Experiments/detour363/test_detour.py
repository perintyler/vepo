import unittest
from collections import Counter

from detour import normalize, pack_pair, reduce_plan, route, valid
from order_blocks import Work
from splice_proof import discover, files


class TestDetour(unittest.TestCase):
    def setUp(self):
        # With bit 1 false a three-file equality cycle is locked.
        self.labels = {i: {i} for i in range(1, 6)}
        self.rules = [(1, -2, 3), (1, -3, 4), (1, -4, 2)]

    def test_mandatory_reversal(self):
        self.assertIsNone(pack_pair(set(), {2, 3, 4}, self.labels, self.rules))
        steps, _ = route(set(), {2, 3, 4}, self.labels, self.rules, [(1,)], (), Work())
        toggles = Counter(i for step in steps for i in step)
        self.assertEqual(toggles, {1: 2, 2: 1, 3: 1, 4: 1})

    def test_all_pairs(self):
        models = [{i for i in self.labels if mask >> (i-1) & 1} for mask in range(32)]
        models = [s for s in models if valid(s, self.rules)]
        self.assertEqual(len(models), 20)
        for start in models:
            for end in models:
                steps, _ = route(start, end, self.labels, self.rules, [(1,)], (), Work())
                current = set(start)
                toggles = Counter()
                for step in steps:
                    self.assertTrue(step)
                    self.assertLessEqual(files(step, self.labels), 2)
                    current ^= step
                    self.assertTrue(valid(current, self.rules))
                    toggles.update(step)
                self.assertEqual(current, end)
                self.assertTrue(all(toggles[i] == 1 for i in start ^ end))
                self.assertLessEqual(toggles.keys() - (start ^ end), {1})

    def test_plan_order(self):
        clauses = [(-1, 2), (-2, 3)]
        self.assertEqual(normalize({2}, [(3,), (2, 1)]), ({1, 2, 3}, [{3}, {1}]))
        reduce_plan(self.labels, clauses, [(3,), (2, 1)])
        for plan in [[(1,), (2,)], [(1, 2, 3)], [(3,), (-3,)], [()]]:
            with self.assertRaises(ValueError):
                reduce_plan(self.labels, clauses, plan)

    def test_untrusted_hints(self):
        for hints in [[(1, 2, 3)], [(7,)], [()]]:
            with self.assertRaises(ValueError):
                discover(self.labels, [], Work(), width=2, hints=hints)
        with self.assertRaises(ValueError):
            discover(self.labels, self.rules, Work(), width=2)
        with self.assertRaises(ValueError):
            route({2}, set(), self.labels, self.rules, [(1,)], (), Work())


if __name__ == "__main__":
    unittest.main()
