import unittest

from inevitable import find, verify


class Forced(unittest.TestCase):
    def test_gap(self):
        d = (1, 2, 5, 10)
        self.assertEqual(len(find(d, 3, 3).pairs), 1)
        self.assertEqual(len(find(d, 3, 2).pairs), 2)
        self.assertFalse(verify(d, 3, 3, ((0, 2), (1, 3))))

    def test_ladder(self):
        d = (1, 3, 5, 15)
        p = find(d, 3, 4)
        self.assertEqual(len(p.pairs), 2)
        self.assertTrue(verify(d, 3, 4, p.pairs))

    def test_invalid(self):
        self.assertFalse(verify([1, 3], 1, 2, ((0, 1), (0, 1))))
        with self.assertRaises(ValueError):
            find([1, 3], 1, 1)
