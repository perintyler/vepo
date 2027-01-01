"""Adversarial checks for sparse, counted repair frontiers."""

import unittest

from order_blocks import Work
from repair_frontier import Frontier
from repair_index import forbidden


class TestFrontier(unittest.TestCase):
    def test_activation_reversal(self):
        index = Frontier([], [(1,)], {}, [("path", (1, -2), 1)])
        x = {1: False, 2: False}
        out = index.prices(x)
        self.assertEqual(out[1, 1, 1].select(0), {1})
        self.assertEqual(out[2, 0, 0].select(0), {1, 2})
        self.assertEqual(index.masks(x).count, 2)

    def test_equivalent_failures(self):
        rows = [(-2, 3), (2, -3)]
        tests = [("new", (2,), ()), ("new", (3,), ())]
        left = forbidden(rows, set(), tests, Work())
        self.assertEqual(len(left), 1)
        index = Frontier(rows, [(1,)], {0: (1, 2), 1: (1, 3)}, [])
        self.assertEqual(index.masks({1: False, 2: True, 3: True}).select(0), {1, 2, 3})
        self.assertEqual(index.masks({1: False, 2: False, 3: False}).select(0), {1})
        with self.assertRaises(ValueError):
            index.prices({1: False})

    def test_no_repair(self):
        index = Frontier([], [(1,)], {0: (1,)}, [])
        self.assertEqual(index.prices({1: False}), {})
        self.assertEqual(index.masks({1: False}).count, 0)
        self.assertEqual(index.masks({1: True}).select(0), set())
        self.assertFalse(Frontier([(1,)], [(-1,)], {}, []).prices({}))

    def test_empty_guard_list(self):
        index = Frontier([], [], {}, [])
        self.assertEqual(index.prices({})[0, 0, 0].select(0), set())

    def test_shared_path(self):
        x = {1: False, 2: False, 3: False}
        common = [(p, (i,), 1) for p in ("Q", "R") for i in (2, 3)]
        for path, expected in [("P", [{2, 3}]), ("Q", [{1, 3}, {2, 3}])]:
            index = Frontier([], [(1, 2), (3,)], {}, [(path, (1,), 2)]+common)
            out = index.prices(x)
            self.assertEqual(set(out), {(2, 2, 4)})
            node = out[2, 2, 4]
            self.assertEqual([node.select(i) for i in range(node.count)], expected)
            self.assertEqual(index.masks(x).count, len(expected))

    def test_thousand_pairs(self):
        guards = [(2*i+1, 2*i+2) for i in range(1000)]
        x = {i: False for g in guards for i in g}
        index = Frontier([], guards, {}, [("same", (i,), 1) for i in x])
        work = Work()
        out = index.prices(x, work)
        self.assertEqual(set(out), {(1000, 1, 1000)})
        node = out[1000, 1, 1000]
        self.assertEqual(node.count, 1 << 1000)
        self.assertEqual(work["arcs"], 2000)
        for rank in (0, 1, 1 << 999, node.count-1):
            expected = {2*i+1+((rank >> i) & 1) for i in range(1000)}
            self.assertEqual(node.select(rank), expected)
        for rank in (-1, node.count):
            with self.assertRaises(IndexError):
                node.select(rank)

    def test_bad_inputs(self):
        for row in [(0,), (True,), (1000001,)]:
            with self.assertRaises(ValueError):
                Frontier([], [row], {}, [])
        with self.assertRaises(ValueError):
            Frontier([], [], {}, [("p", (1,), -1)])
        with self.assertRaises(OverflowError):
            Frontier([], [(1, i) for i in range(2, 13)], {}, [])

    def test_price_only_coordinate(self):
        # The first alternative removes two chunks on distinct paths,
        # plus a conditional chunk. The second forces two toggles on one path.
        index = Frontier([(-2, 3), (2, -3)], [(-1, 2)], {},
                         [("p", (1,), 5), ("q", (1,), 1), ("q", (1, 4), 7),
                          ("r", (2,), 4), ("r", (3,), 4)])
        x = {1: True, 2: False}
        self.assertEqual(index.mask_support, {1, 2})
        self.assertEqual(index.support, {1, 2, 4})
        self.assertEqual(index.masks(x).count, 2)
        self.assertEqual(set(index.prices({**x, 4: False})), {(1, 2, 6), (2, 1, 8)})
        self.assertEqual(set(index.prices({**x, 4: True})), {(1, 2, 13), (2, 1, 8)})


if __name__ == "__main__":
    unittest.main()
