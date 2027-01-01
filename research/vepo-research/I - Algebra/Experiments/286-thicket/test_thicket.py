import unittest

from thicket import boolean, numeric, shape, size


class Thicket(unittest.TestCase):
    def test_fork(self):
        t = shape([b'a/b/c/d/x', b'a/b/c/d/y/z'])
        self.assertEqual((size(t), boolean(t), numeric(t)), (7, 5, 4))
        self.assertEqual(numeric(t, 14), 4)
        self.assertEqual(numeric(t, 0), 0)
        self.assertEqual(numeric(t*3), 12)
        self.assertEqual(boolean(t*3), 15)

    def test_chains(self):
        for n in range(1, 9):
            f = shape([b'/'.join([b'x']*n)])
            self.assertEqual(numeric(f), 1 + (n-1).bit_length())
            self.assertEqual(numeric(f), boolean(f))
        with self.assertRaises(ValueError):
            shape([b'x', b'x/y'])
