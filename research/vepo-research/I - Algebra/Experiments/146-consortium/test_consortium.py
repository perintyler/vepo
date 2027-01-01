import unittest

from consortium import check, product_plan, cover_instance


class Consortium(unittest.TestCase):
    def test_resets(self):
        probes = [(0, 0, 1), (1, 1, 2)]
        self.assertIsNone(check(3, ['x', ''], probes))
        self.assertEqual(check(3, ['x', 'x'], probes), (0, 0))

    def test_product(self):
        z = product_plan(3, ['x','y','x'], [3, 1, 2],
                         [(0, 1, 2), (0, 2, 1), (1, 2, 7)])
        self.assertEqual(z.cost, 9)
        self.assertEqual(len(z.probes), 4)
        self.assertIsNone(check(3, ['x','y','x'], z.probes))

    def test_cover(self):
        k, f, free, paid = cover_instance([{0}, {1}], 2)
        self.assertIsNotNone(check(k, f, free+paid[:1]))
        self.assertIsNone(check(k, f, free+paid))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            product_plan(3, ['a'], [1], [(1, 2, 1)])
        with self.assertRaises(ValueError):
            check(2, ['x'], [(1, 0, 1)])
