import unittest

from subspaces import basis, merge, rank, required, section, size, unrank


class Subspaces(unittest.TestCase):
    def test_section(self):
        files = section()[:432]
        self.assertEqual(len(set(files)), 432)
        self.assertEqual(size(10), 229755605)
        a = rank(10, files[:3])
        b = rank(10, files[2:5])
        self.assertEqual(merge(10, a, b), rank(10, files[:5]))
        self.assertEqual(required(10, merge(10, a, b), files),
                         required(10, a, files) | required(10, b, files))

    def test_canonical(self):
        self.assertEqual(basis([7, 6, 1]), basis([1, 7]))
        for i in range(size(5)):
            self.assertEqual(rank(5, unrank(5, i)), i)

    def test_reject(self):
        with self.assertRaises(ValueError):
            required(3, 0, [3])
        with self.assertRaises(ValueError):
            rank(2, [4])
        with self.assertRaises(ValueError):
            unrank(3, size(3))
