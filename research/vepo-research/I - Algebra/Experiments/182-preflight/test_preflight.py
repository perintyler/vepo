import unittest
from preflight import Preflight


class PreflightTests(unittest.TestCase):
    def test_minimum(self):
        self.assertEqual([Preflight([3, 12], t).size for t in range(5)], [4, 5, 7, 11, 16])
        self.assertEqual([Preflight([1, 6], t).size for t in range(4)], [4, 4, 6, 8])

    def test_loss(self):
        z = Preflight([3, 12], 2)
        x = z.label(3, 0)
        y = z.label(12, 8)
        self.assertEqual(z.bypass(x), 3)
        self.assertEqual(z.bypass(z.merge(x, y)), 12)
        self.assertEqual(z.merge(x, y), z.label(15, 8))

    def test_validation(self):
        with self.assertRaises(ValueError):
            Preflight([3, 6], 0)
        z = Preflight([3], 0)
        with self.assertRaises(ValueError):
            z.label(1, 1)
        with self.assertRaises(ValueError):
            z.bypass(z.size)
