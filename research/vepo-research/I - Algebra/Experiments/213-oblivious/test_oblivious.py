from math import factorial
from unittest import TestCase

from channels import Test as Row
from oblivious import blocks, distribution, grants, private_pairs


class Oblivious(TestCase):
    def test_tight(self):
        for n in range(1, 5):
            count = total = 0
            for path, w in distribution(n):
                count += w
                x = 0
                for i in path:
                    y = x | (1 << i)
                    total += w * (grants(n, x) != grants(n, y))
                    x = y
            self.assertEqual(count, n*factorial(n)**2)
            self.assertEqual(2*total, (n+1)*count)

    def test_pair(self):
        tests = [Row(4, 3, 2, 1), Row(5, 12, 8, 4), Row(6, 13, 8, 1)]
        self.assertEqual(private_pairs([1, 2, 4, 8], tests), [(4, 0, 1), (5, 2, 3)])

    def test_bad(self):
        self.assertRaises(ValueError, list, blocks([1, 0], 1, [0, 1]))
