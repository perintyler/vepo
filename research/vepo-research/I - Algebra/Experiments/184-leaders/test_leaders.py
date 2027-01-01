import unittest
from leaders import design


class Leaders(unittest.TestCase):
    def test_anchor_bound(self):
        z = design([6, 1, 1], 3, [7, 4, 5])
        self.assertEqual((z.unconstrained, z.lower), (13, 15))
        self.assertEqual(z.blocks.groups, (6, 1))

    def test_unattained(self):
        z = design([14, 1, 1, 1], 3, [1, 2, 3, 4])
        self.assertIsNone(z.blocks)
        self.assertEqual(z.lower, 6)

    def test_validate(self):
        with self.assertRaises(ValueError):
            design([0, 0], 3, [1, 2])
