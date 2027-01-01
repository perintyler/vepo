import unittest

from prices import candidates, check, quantize


class PriceTests(unittest.TestCase):
    def test_rounding_limit(self):
        edges = [(0, 1, 1), (1, 2, 1), (0, 2, 1)]
        rows = [[0, 0, 3], [0, 3, 0], [3, 0, 0]]
        prices = [(-1, 1), (2, 1), (1, 2)]
        r = check(rows, edges, [0, 0, 1], 2, prices)
        self.assertEqual((r.lower, r.price), (3, 2))
        self.assertTrue(r.certified)
        twice = check([[2*y for y in c] for c in rows],
                      [(i, j, 2) for i, j, w in edges], [0, 0, 1], 1, prices)
        self.assertEqual((twice.lower, twice.price), (3, 4))
        self.assertFalse(twice.certified)

    def test_traps(self):
        rows = [[0, 1], [1, 0]]
        edges = [(0, 1, 1)]
        z = check(rows, edges, [0, 1], 1, [[99]])
        self.assertEqual(z.offsets, (-98,))
        self.assertFalse(z.certified)
        for x, q, f in [([1, 0], 1, [[1]]), ([0, 1], 0, [[1]]),
                        ([0, 1], 1, [[1.0]]), ([0, 1], 1, [])]:
            with self.assertRaises(ValueError):
                check(rows, edges, x, q, f)

    def test_produce(self):
        args = ([[0, 3], [3, 0]], [(0, 1, 2)], [0, 1])
        for _, f in candidates(*args, passes=12, omega=1):
            z = check(*args, 8, quantize(f, 8))
        self.assertTrue(z.certified)
        self.assertEqual(z.price, 2)
        self.assertTrue(check([], [], [], 1, []).certified)
