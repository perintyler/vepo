"""Witness radii from the order of linked decisions."""

import unittest

from support import support_bound, _cyclic_masks


class SupportTests(unittest.TestCase):
    def test_order(self):
        p = [(i, (), (i,)) for i in range(18)]
        self.assertEqual(support_bound(p, p), 1)
        self.assertEqual(support_bound(p, p[::-1]), 2)
        self.assertEqual(support_bound(p, p[::-1], max_pairs=0, max_states=0), 2)

    def test_hidden_three(self):
        w = [('y', 'b', ''), ('z', '', 'a'), ('y', '', 'b'), ('z', 'a', '')]
        a = [('ba',)] + w
        b = [('x', 'ba', '')] + w + [('x', '', 'ba')]
        self.assertEqual(support_bound(a, b), 3)

    def test_equal_lengths(self):
        p = [(i, 'x', 'y') for i in range(100)]
        self.assertEqual(support_bound(p, p[::-1]), 1)
        self.assertEqual(support_bound([('abc',)], []), 0)

    def test_unequal_slopes(self):
        p = [(i, '', 'a') for i in range(30)]
        self.assertEqual(support_bound(p, []), 1)

    def test_cycles(self):
        self.assertFalse(_cyclic_masks([0, 1, 1, 0], 2)[3])
        self.assertTrue(_cyclic_masks([0, 1, 0, 1], 2)[3])
        self.assertTrue(_cyclic_masks([0, 1, 2] * 3, 3)[7])
        with self.assertRaises(ValueError):
            support_bound([], [], max_states=-1)
