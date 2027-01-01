import unittest
from streams import Stream, overhead


class StreamTests(unittest.TestCase):
    def test_delete(self):
        z = Stream([0, 1, 2, 3], int.__or__, [1, 2], [3, 4, 5])
        for w in range(3, 6):
            x = z.encode(1, 1, w)
            y = z.encode(2, 2, w)
            self.assertEqual(z.merge(x, y, w), z.encode(3, 3, w))

    def test_impossible(self):
        self.assertEqual(overhead([0, 3], [3], [1, 2]), 1)
        with self.assertRaises(ValueError):
            Stream([0, 3], max, [3], [1, 2])

    def test_reject(self):
        z = Stream([0], max, [1], [0, 2])
        self.assertEqual(z.read(0, 0), (0, 0, 0))
        with self.assertRaises(ValueError):
            z.read(2, 2)
        with self.assertRaises(ValueError):
            Stream([0], max, [1, 1], [1, 2, 3])
