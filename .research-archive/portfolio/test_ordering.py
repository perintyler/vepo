import unittest
from ordering import order, remap, restore

class TestOrder(unittest.TestCase):
    def test_permutation_helpers(self):
        signals, rules = [((0, 2), 1, -4)], [((2, 1), 'PUPP')]
        p = order(3, signals, rules)
        self.assertEqual(set(p), {0, 1, 2})
        ns, nr = remap(p, signals, rules)
        self.assertEqual(ns[0][1:], (1, -4))
        self.assertEqual(nr[0][1], 'PUPP')
        self.assertEqual(restore(p, 5), sum((1 << old) for j, old in enumerate(p) if 5 >> j & 1))

if __name__ == '__main__':
    unittest.main()
