import unittest

from oneway import solve


class OneWay(unittest.TestCase):
    def test_reject(self):
        with self.assertRaises(ValueError):
            solve([1, 3], [1, 0])

    def test_shared(self):
        self.assertEqual(len(solve([1, 2, 7, 11], [0, 0, 1, 1]).records), 1)
        self.assertEqual(solve([], []).records, ())

    def test_locked(self):
        p = solve([1, 3, 5, 15], [0, 0, 1, 1])
        self.assertEqual(p.records, ((0, 2), (1, 3)))
