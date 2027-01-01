from itertools import combinations
import unittest

from cells import Cells


class CellsTest(unittest.TestCase):
    def test_all_pending(self):
        for h, k, t in ((8, 2, 4), (8, 2, 5), (8, 3, 8), (7, 3, 3)):
            codec = Cells(h, k, t)
            for j in range(k + 1):
                for missed in combinations(range(h), j):
                    word = codec.encode(iter(missed))
                    self.assertEqual(len(word), codec.width)
                    decoded = Cells(h, k, t).decode(word)
                    self.assertTrue(set(missed) <= decoded)
                    self.assertLessEqual(len(decoded), t)

    def test_uneven(self):
        codec = Cells(9, 2, 5)
        self.assertEqual((codec.cells, codec.width), (4, 3))
        self.assertEqual(codec.decode(codec.encode([0, 0, 8])), {0, 1, 2, 7, 8})
        self.assertEqual(Cells(8, 3, 8).encode([]), "")

    def test_sparse(self):
        codec = Cells(10**18, 2, 4)
        wanted = {12, 10**18 - 1}
        self.assertTrue(wanted <= codec.decode(codec.encode(wanted)))

    def test_errors(self):
        for args in ((5, 1, 6), (1, 0, 1), (3, 3, 2), (3, True, 2)):
            with self.assertRaises(ValueError):
                Cells(*args)
        codec = Cells(8, 2, 4)
        for invalid in ([8], [-1], [0, 1, 2], [1, True], [0, 0.0]):
            with self.assertRaises(ValueError):
                codec.encode(invalid)
        for invalid in ("", "11", "111", "110", "0000", 0, "01a"):
            with self.assertRaises(ValueError):
                codec.decode(invalid)
