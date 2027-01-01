import unittest

from unorder import relax


class Routing(unittest.TestCase):
    def test_skip(self):
        # 0→3 and 2→4, order on B reversed. Only 2→4 survives.
        z = relax([1, 2, 4, 9, 20], "AAABB", (0, 1, 2, 4, 3))
        self.assertTrue(z.exact)
        self.assertEqual(z.order, (1, 2, 5, 29, 21))
        self.assertEqual(z.height, 4)

    def test_limit(self):
        z = relax([1, 2, 5, 10], "AABB", (0, 1, 3, 2), limit=0)
        self.assertFalse(z.exact)
        self.assertEqual(z.height, 4)

    def test_no_demands(self):
        z = relax([1, 2, 4], "AAA", range(3))
        self.assertEqual((z.height, z.loss), (1, 0))
