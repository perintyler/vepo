import unittest
from partition import Cursor, freeze, split, take
from queries import (select, rank, distances, top_five, opposite, pairs,
                     best_at_distance, moments)


class Queries(unittest.TestCase):
    def test_repair(self):
        binding = ("base", "check", "env", "A", "B", "C")
        space = freeze(binding, 3, [((0, 1, 2), "PPPFPPPP")])
        graph = space.graph
        weights = [4, 3, -1]
        self.assertEqual(space.count, 7)
        self.assertEqual(top_five(graph, weights), (7, 1, 2, 5, 6))
        self.assertEqual(opposite(graph, weights, 3), (3, 4, 6))
        self.assertEqual(pairs(graph), ((3, 1, 2), (1, 3, 2), (2, 2, 4)))
        self.assertEqual(distances(graph, 3), (0, 3, 3, 1))
        self.assertEqual(best_at_distance(graph, weights, 3), (None, 7, 5, 4))
        self.assertEqual(moments(graph, weights), (17, 75))
        self.assertEqual(rank(graph, 3), 3)
        self.assertIsNone(select(graph, -1))
        self.assertIsNone(select(graph, 7))
        left, right = split(Cursor(space, 0, 7), 2)
        self.assertEqual(take(space, right)[0], 4)
        self.assertEqual(left.stop, right.next_rank)
        moved = freeze(("other",) + binding[1:], 3, [((0, 1, 2), "PPPFPPPP")])
        with self.assertRaises(ValueError):
            take(moved, left)
        with self.assertRaises(ValueError):
            take(freeze(binding, 3, []), left)

    def test_empty(self):
        for status in "PUF":
            space = freeze(("base", "check", "env"), 0, [((), status)])
            cursors = split(Cursor(space, 0, space.count), 4)
            self.assertEqual(sum(take(space, c) is not None for c in cursors),
                             int(status == "P"))

    def test_jump_and_resume(self):
        space = freeze(("base", "check", "env") + tuple(map(str, range(128))), 128, [])
        _, _, _, last = split(Cursor(space, 0, space.count), 4)
        mask, after = take(space, last)
        self.assertEqual(mask, 3 << 126)
        self.assertEqual(take(space, split(after, 5)[0])[0], mask + 1)


if __name__ == "__main__":
    unittest.main()
