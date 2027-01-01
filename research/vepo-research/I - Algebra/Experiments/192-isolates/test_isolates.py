import unittest

from isolates import allocate, packing, separate


class Isolates(unittest.TestCase):
    def test_cube(self):
        graph = [14, 13, 11, 7]
        self.assertEqual(separate(graph), 15)
        self.assertEqual(allocate(graph, 2, [1, 2, 1]), (1, 6, 8))
        self.assertEqual(packing(graph, 3), (3, ()))

    def test_packed(self):
        graph = [14, 13, 11, 7, 0]
        self.assertEqual(packing(graph, 2), (9, (15,)))
        self.assertIsNone(allocate(graph, 2, [0, 0]))
        self.assertRaises(OverflowError, allocate, graph, 2, [0, 0], 0)

    def test_reject(self):
        for graph in ([1], [2, 0], [-1], [2]):
            self.assertRaises(ValueError, packing, graph, 2)
        self.assertRaises(ValueError, allocate, [0], 1, [0])
