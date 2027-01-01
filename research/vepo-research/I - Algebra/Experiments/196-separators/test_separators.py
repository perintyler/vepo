import unittest

from separators import Independent, choose, components


class Separators(unittest.TestCase):
    def test_covers(self):
        self.assertEqual(components((1, 3, 7), 2), (1, 4))
        # A second saturated path bypasses the shared job.
        self.assertEqual(components((1, 3, 5, 15), 2), (13,))
        self.assertRaises(ValueError, Independent, (1, 3), (), (1, 2), 2, 1)

    def test_padding(self):
        z = Independent((1, 3, 7), (1,), (1, 4), 5, 1)
        self.assertEqual(z.volume, 32)
        for x in (0, 1, 3, 7):
            for y in (0, 1, 3, 7):
                self.assertEqual(z.merge(z.encode(x), z.encode(y)), z.encode(x | y))

    def test_guard(self):
        self.assertIsNone(choose((1, 3), (), (1, 2)))
        self.assertRaises(ValueError, Independent, (1,), (0,), (0, 0), 3, 0)
        self.assertRaises(OverflowError, choose, (1,), (), (1, 0), budget=0)
