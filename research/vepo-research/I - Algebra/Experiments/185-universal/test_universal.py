import unittest
from universal import Frontier, factor


class Universal(unittest.TestCase):
    def test_zeros(self):
        self.assertLess(factor(4, 1)*factor(2, 0), factor(2, 1)*factor(4, 0))
        self.assertEqual(Frontier([1, 1], [1, 2]).at(4).work, 0)

    def test_codec(self):
        f = Frontier([3, 2], [4, 7])
        for labels in range(4, 33):
            p = f.at(labels)
            z = p.encode([7, 24])
            self.assertLessEqual(z.size, labels)
            self.assertEqual(z.gain, 26-p.work)
            self.assertEqual(5-z.keep.bit_count(), sum(p.residuals))

    def test_reject(self):
        with self.assertRaises(ValueError):
            Frontier([1, 2], [1, 2])
        with self.assertRaises(ValueError):
            Frontier([1], [1]).at(1)
        with self.assertRaises(OverflowError):
            Frontier([4], [1], budget=1)
