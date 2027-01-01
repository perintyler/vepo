from itertools import product
from types import SimpleNamespace
import unittest

from minimum_route import Minimum, Work, check, formula, index, learn, repair, valid


class TestMinimum(unittest.TestCase):
    def setUp(self):
        self.edge = frozenset({1, 2, 3})
        self.labels = {i: {i} for i in range(1, 6)}
        self.rules = [(-1, 2, 4, 5), (-2, 3, 4, 5), (-3, 1, 4, 5)]
        self.groups = {i: {i} for i in self.labels}
        self.groups[4].add(6)

    def lower(self, pools):
        return check(self.rules, self.labels, self.groups, set(), self.edge, pools, Work())

    def test_disjoint_payments(self):
        pools = learn(index(self.rules), self.labels, [self.edge], set(), self.edge, Work())
        self.assertEqual(pools, [(self.edge, {4, 5})])
        self.assertEqual(self.lower(pools), 1)
        for wrong in (pools * 2, [(self.edge, {4})], [(self.edge, {1, 4, 5})],
                      [({1, 2}, {4, 5})], [({1, 2, 4}, {4, 5})]):
            with self.assertRaises(ValueError):
                self.lower(wrong)
        self.groups[5].add(6)
        with self.assertRaises(ValueError):
            self.lower(pools)

    def test_weighted_choice(self):
        router = SimpleNamespace(groups=self.groups, rules=self.rules,
                                 labels=self.labels, basis=[self.edge])
        active, rows = formula(router, set(), self.edge, [(self.edge, {4, 5})], Work())
        self.assertNotIn(4, active)
        mid = repair(active, rows, self.edge, Work())
        self.assertIn(5, mid)
        self.assertTrue(valid(mid, self.rules))

    def test_backtracking_and_empty(self):
        rows = [(1, 2), (-1, 2), (-1, -2)]
        self.assertEqual(repair({1, 2}, rows, set(), Work()), {2})
        self.assertIsNone(repair({1, 2}, rows + [(-2,)], set(), Work()))
        self.assertIsNone(repair(set(), [()], set(), Work()))
        self.assertEqual(repair(set(), [], set(), Work()), set())

    def test_two_segments_can_be_insufficient(self):
        router = object.__new__(Minimum)
        router.labels = router.groups = self.labels
        router.rep = {i: i for i in self.labels}
        router.basis = [self.edge, frozenset({2, 3, 4})]
        models = {"00000", "10000", "11100", "11110", "00001", "01111", "11101"}
        router.rules = router.clauses = [
            tuple(-i if bit == "1" else i for i, bit in enumerate(row, 1))
            for row in product("01", repeat=5) if "".join(row) not in models]
        router.occurrences = index(router.rules)
        record, moves = router.between(set(), {1, 2, 3, 4})
        self.assertEqual(record["status"], "unresolved")
        self.assertIsNone(moves)
        self.assertEqual(record["lower"], 0)

    def test_repair_exhaustive(self):
        rows = [(x, y) for x in (1, -1) for y in (2, -2)]
        for m in range(16):
            cnf = [r for j, r in enumerate(rows) if m >> j & 1]
            choices = [set(), {1}, {2}, {1, 2}]
            for preferred in choices:
                z = repair({1, 2}, cnf, preferred, Work())
                self.assertEqual(z is not None, any(valid(s, cnf) for s in choices))
                if z is not None:
                    self.assertTrue(valid(z, cnf))


if __name__ == "__main__":
    unittest.main()
