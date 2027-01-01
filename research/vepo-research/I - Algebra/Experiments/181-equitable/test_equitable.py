import unittest

from equitable import certify, layered


class Equitable(unittest.TestCase):
    def test_anchor(self):
        g = [6, 5, 3, 0, 0, 0, 0]
        self.assertEqual(layered(g, 7).cost, 17)
        with self.assertRaises(ValueError):
            layered(g, 9)

    def test_miss(self):
        g = [14, 1, 1, 1, 0]
        self.assertIsNone(layered(g, 3))
        self.assertEqual(layered(g, 3, [4, 2, 3]).cost, 13)

    def test_certificate(self):
        for groups in [(3, 4), (1, 2), (1, 2, 5)]:
            with self.assertRaises(ValueError):
                certify([2, 1, 0], groups)
