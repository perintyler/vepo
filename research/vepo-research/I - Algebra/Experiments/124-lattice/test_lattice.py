import unittest

from lattice import _log_sizes, checkpoint


class LatticeTests(unittest.TestCase):
    def test_nonlocal_hole(self):
        z = checkpoint([[0]*3, [0]*2], [(0, 1, 1, 1), (1, 1, 0, 2)])
        self.assertEqual(z.domains, ((0, 2), (0, 1)))
        self.assertEqual(z.volume, 1)
        self.assertFalse(z.optimal((1, 0)))
        self.assertTrue(z.maximum(((2,), (1,))))

    def test_choice(self):
        z = checkpoint([[0, 0]]*2, [(0, 1, 1, 1)])
        self.assertEqual(z.volume, 2)
        self.assertEqual(z.least, ((0,), (0, 1)))
        self.assertEqual(z.greatest, ((0, 1), (1,)))
        self.assertFalse(z.maximum(z.domains))
        self.assertFalse(z.maximum(((0,), (1,))))
        self.assertFalse(z.maximum(((0, 0), (1,))))

    def test_balanced(self):
        z = checkpoint([[0]*3]*2, [(0, k, 1, k) for k in [1, 2]])
        self.assertEqual(z.volume, 4)
        self.assertEqual(z.least, ((0, 1), (1, 2)))
        self.assertEqual(z.least, z.greatest)
        s = _log_sizes([6, 6])
        self.assertEqual(s[2]+s[6], s[3]+s[4])

    def test_sparse(self):
        z = checkpoint([[8, -2, 3, -2]], [])
        self.assertEqual(z.cost, -2)
        self.assertEqual(z.least, ((1, 3),))
        self.assertFalse(z.maximum(((1, 2, 3),)))

    def test_boundaries(self):
        self.assertEqual(checkpoint([], []).volume, 1)
        self.assertIsNone(checkpoint([[0]], [(0, 0, 0, 1)]))
        with self.assertRaises(ValueError):
            checkpoint([[0]], [(0, 2, 0, 1)])
        with self.assertRaises(ValueError):
            checkpoint([[]], [])
