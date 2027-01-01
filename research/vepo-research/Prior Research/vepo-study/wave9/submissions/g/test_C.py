import unittest
from C import order, remap, restore


class CTests(unittest.TestCase):
    def test_greedy_order_and_ties(self):
        self.assertEqual(order(3, [], []), (0, 1, 2))
        signals = [((0, 2), 1, 1)]
        self.assertEqual(order(3, signals, []), (1, 0, 2))

    def test_remap_preserves_scope_order_and_restore(self):
        permutation = (2, 0, 1)
        signals = [((1, 2), 7, -4)]
        rules = [((2, 0), "FUPP")]
        self.assertEqual(remap(permutation, signals, rules),
                         ( [((2, 0), 7, -4)], [((0, 1), "FUPP")] ))
        self.assertEqual(restore(permutation, 0b101), 0b101)
        self.assertEqual(restore(permutation, 0b001), 0b100)


if __name__ == "__main__":
    unittest.main()
