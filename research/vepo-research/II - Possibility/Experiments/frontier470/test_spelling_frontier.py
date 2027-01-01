import unittest

from spelling_compile import check
from spelling_cost import Dictionary, Work
from spelling_frontier import allocate, lower_bound, verify_length
from spelling_program import compile_tables, emit


class FrontierTest(unittest.TestCase):
    def setUp(self):
        self.work = Work()
        self.t = Dictionary(2, set(), {b"aa", b"ab", b"ac"}, {b"ba": 1}, self.work)
        self.exact = [0, 1, [[1, 8]]]
        self.relaxed = [1, 2, [[1, 6]]]

    def test_both_endpoints_and_native(self):
        curve = verify_length(self.t, [self.exact, self.relaxed], self.work, 1)
        self.assertEqual(curve, [(0, 8, [0]), (1, 6, [1])])
        for limit, expected in enumerate([8, 6]):
            slots, allowed, menus = allocate({2: curve}, limit, self.work)
            self.assertEqual((slots, allowed), (expected, {2: limit}))
            tables = {2: self.t}
            flags, arrays = compile_tables(tables, self.work, menus=menus)
            source, _ = emit(arrays)
            self.assertGreater(check(source, flags, tables, self.work, 5,
                                     menus=menus, allowances=allowed), 0)

    def test_invalid_intervals_or_masks(self):
        for records in ([self.exact], [self.relaxed], [self.exact, self.exact],
                        [[1, 1, [[1, 8]]]], [[0, 4, []], self.relaxed],
                        [[0, 1, [[0, 8]]], self.relaxed],
                        [[0, 1, [[8, 8]]], self.relaxed],
                        [[0, 1, [[1, 7]]], self.relaxed]):
            with self.subTest(records=records), self.assertRaises(ValueError):
                verify_length(self.t, records, self.work, 1)

    def test_price_tree(self):
        # Triangle. Include position zero and pay for clause 110, or deny
        # it and pay for 011 and 101 on different residual positions.
        def verify(tree):
            lower_bound(tree, [1, 1, 1], 2, lambda mask: mask, self.work)

        verify([0, [[6, 1]], [[3, 1], [5, 1]]])
        for tree in ([[3, 1], [5, 1]], [0, [[3, 1]], [[3, 1], [5, 1]]],
                     [0, [], []], [0, [0, [], []], []], [[1, -1], [3, 3]]):
            with self.subTest(tree=tree), self.assertRaises(ValueError):
                verify(tree)

    def test_at_most_allocation(self):
        curves = {2: [(0, 17, [0, 1]), (2, 9, [1])],
                  3: [(0, 12, [0, 1]), (3, 7, [0])]}
        for b, expected in enumerate([29, 29, 21, 21, 21, 16]):
            slots, used, _ = allocate(curves, b, self.work)
            self.assertEqual(slots, expected)
            self.assertLessEqual(sum(used.values()), b)
