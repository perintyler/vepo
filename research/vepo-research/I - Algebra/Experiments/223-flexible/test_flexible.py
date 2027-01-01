from unittest import TestCase

from flexible import extend, layers, sparse


class FlexibleTest(TestCase):
    def test_later(self):
        self.assertEqual(sparse([1, 2, 6], [(0, 6)]).order, (1, 2, 7))

    def test_height(self):
        d = [1, 2, 4]
        rows = [(0, 2), (1, 4)]
        self.assertEqual(layers(d, rows), [1, 2, 4])
        self.assertIsNone(sparse(d, rows, height=2))
        self.assertEqual(sparse(d, rows, height=3).added, 3)

    def test_conflict(self):
        self.assertIsNone(layers([1, 2], [(0, 2), (1, 1)]))
        self.assertRaises(ValueError, extend, [1, 3], 1, 0)
