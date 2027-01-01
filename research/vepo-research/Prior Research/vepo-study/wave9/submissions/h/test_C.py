import unittest
from C import order, remap, restore

class Tests(unittest.TestCase):
    def test_empty_and_tie_order(self):
        self.assertEqual(order(4, [], []), (0, 1, 2, 3))
        self.assertEqual(order(3, [((0, 2), 1, 4)], []), (1, 0, 2))

    def test_remap_preserves_scope_order_and_restore(self):
        p = (2, 0, 1)
        sig, rules = remap(p, [((1, 2, 0), 7, -3)], [((2, 0), 'PUFU')])
        self.assertEqual(sig, [((2, 0, 1), 7, -3)])
        self.assertEqual(rules, [((0, 1), 'PUFU')])
        self.assertEqual(restore(p, 0b101), 0b110)

if __name__ == '__main__':
    unittest.main()
