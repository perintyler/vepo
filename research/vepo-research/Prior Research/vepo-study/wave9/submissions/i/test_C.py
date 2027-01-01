import unittest
from C import order, remap, restore


class OrderTests(unittest.TestCase):
    def test_greedy_and_duplicates(self):
        self.assertEqual(order(3, [((0, 1), 1, 1), ((0, 1), 2, 2)], []), (2, 0, 1))
        # Rows count separately, while an open rule's assigned bits count once.
        self.assertEqual(order(3, [], [((0, 1), 'PPPP'), ((0, 1), 'PPPP')]), (2, 0, 1))

    def test_relabel_preserves_scope_order_and_tables(self):
        sig = [((2, 0), 4, -1)]
        rules = [((1, 2), 'PFUU')]
        ns, nr = remap((2, 0, 1), sig, rules)
        self.assertEqual(ns, [((0, 1), 4, -1)])
        self.assertEqual(nr, [((2, 0), 'PFUU')])
        for mask in range(8):
            permuted = sum(((mask >> b) & 1) << i for i, b in enumerate((2, 0, 1)))
            self.assertEqual(restore((2, 0, 1), permuted), mask)

    def test_empty(self):
        self.assertEqual(order(0, [], []), ())
        self.assertEqual(restore((), 0), 0)


if __name__ == '__main__':
    unittest.main()
