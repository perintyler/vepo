import unittest

from clauses import factors


class Clauses(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(factors((1, 2), (0, 3)), (3,))
        self.assertEqual(factors((1, 2), (3,)), (1, 2))
        self.assertEqual(factors((1, 2), (0, 1, 2, 3)), ())

    def test_implicit_separator(self):
        # OR of the two children. No single vertex is determined.
        self.assertEqual(factors((1, 3, 5), (1, 7)), (1, 6))
        self.assertEqual(factors((1, 3, 5), (7,)), (7,))

    def test_reject(self):
        self.assertRaises(ValueError, factors, (1, 2), (1, 2, 3))
        self.assertRaises(ValueError, factors, (1, 3), (2, 3))
        self.assertRaises(ValueError, factors, (1,), ())
