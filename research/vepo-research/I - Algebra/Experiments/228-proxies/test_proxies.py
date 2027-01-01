from unittest import TestCase

from proxies import refine


class ProxyTests(TestCase):
    def test_trade(self):
        p = [1, 2, 7, 8, 24, 40]
        q = [1, 2, 7, 8, 25, 42]
        self.assertEqual(refine(p, [q], 2)[0].edges, ((2, 3),))
        self.assertEqual(refine(p, [q], 4)[0].added, 2)
        self.assertIsNone(refine(p, [q], 1)[0])

    def test_cap(self):
        self.assertEqual(refine([1, 2], [[1, 3]], 2, 0), (None, 0, False))

    def test_negative(self):
        self.assertRaises(ValueError, refine, [1], [[1]], -1)
