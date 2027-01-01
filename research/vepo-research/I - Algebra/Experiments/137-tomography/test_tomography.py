from unittest import TestCase

from tomography import reconstruct


class TomographyTests(TestCase):
    def test_two_phase_ambiguity(self):
        def long(a, b):
            return int(0 < a < 3 or 0 < b < 3)

        def short(a, b):
            return sum(i < a <= j or i < b <= j for i, j in [(0, 1), (1, 2)])
        for k in range(4):
            self.assertEqual(long(k, k), short(k, k))
        self.assertEqual(reconstruct(3, long).edges, ((0, 2, 1),))
        self.assertEqual(reconstruct(3, short).edges, ((0, 1, 1), (1, 2, 1)))

    def test_gauge(self):
        z = reconstruct(4, lambda a, b: 4+a-2*b)
        self.assertEqual(z.baseline, -4)
        self.assertEqual(z.costs, ((1, 0, 2),)*4)
        self.assertEqual(z.price((1, 0, 2, 0)), 0)

    def test_order(self):
        z = reconstruct(2, lambda a, b: 3*int(a == 1 or b == 1))
        self.assertEqual(z.edges, ((0, 1, 3),))
        self.assertIsNone(z.price([1, 0]))
        self.assertEqual(z.price([0, 2]), 3)
        with self.assertRaises(ValueError):
            z.price([0, 3])

    def test_boundaries(self):
        self.assertEqual(reconstruct(0, lambda a, b: 7).price([]), 7)
        with self.assertRaises(ValueError):
            reconstruct(2, lambda a, b: -int(a == 1 or b == 1))
        with self.assertRaises(ValueError):
            reconstruct(1, lambda a, b: None)
