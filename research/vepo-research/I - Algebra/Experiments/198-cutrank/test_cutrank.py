from unittest import TestCase

from cutrank import Cut, family, optimize, signatures


class CutTests(TestCase):
    def test_chain(self):
        self.assertEqual(signatures((1, 3, 7), 3)[0], {0, 3})
        self.assertEqual(optimize((1, 3, 7)), (2, 6, (0, 1, 2)))
        self.assertRaises(ValueError, Cut, (1, 3), 2)

    def test_schedule(self):
        d = (1, 2, 5, 10)
        self.assertEqual(optimize(d), (2, 7, (0, 2, 1, 3)))
        self.assertEqual(len(signatures(d, 3)[0]), 4)
        self.assertRaises(OverflowError, optimize, d, 4)
        self.assertRaises(OverflowError, family, [1], 0)

    def test_transitive(self):
        # 0 < 1 < 3, 0 < 2. Prefix {0,1} gives 3 signatures vs 4 raw.
        d = (1, 3, 5, 11)
        self.assertEqual(signatures(d, 3)[0], {0, 1, 3})
        self.assertEqual(family([1, 2])[0], {0, 1, 2, 3})
