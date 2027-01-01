import unittest

from polarity import Affine, Common


class Polarity(unittest.TestCase):
    def test_neighborhoods(self):
        z = Common([2, 5, 2])
        self.assertEqual(z.tests(z.label(1)), 5)
        self.assertEqual(z.merge(z.label(1), z.label(4)), z.label(5))
        with self.assertRaises(ValueError):
            Common([0, 1])
        with self.assertRaises(OverflowError):
            Common([2, 5, 2], budget=2)

    def test_affine(self):
        g = Affine(5)
        masks = [sum(1 << j for j in range(g.n) if g.missing(x, j))
                 for x in range(g.size)]
        for x, a in enumerate(masks):
            for y, b in enumerate(masks):
                self.assertEqual(masks[g.merge(x, y)], a & b)

    def test_validation(self):
        with self.assertRaises(ValueError):
            Affine(49)
        self.assertEqual((Affine(65537).size-1).bit_length(), 34)
