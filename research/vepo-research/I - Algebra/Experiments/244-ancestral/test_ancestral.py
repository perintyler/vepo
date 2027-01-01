import unittest

from ancestral import catalog, first_path


class Ancestral(unittest.TestCase):
    def test_detour(self):
        ps = [(-1,), (-1, 0)]
        masks = {(-1, 0): 1, (-1, 1): 0, (0, 1): 1}
        r, moves, size = catalog(ps, masks, masks, 0)
        self.assertEqual(r[0].path, first_path(ps))
        self.assertEqual(r[1].cost, 2)

    def test_same(self):
        ps = [(-1,), (-1, 0)]
        masks = {(-1, 0): 1, (-1, 1): 1, (0, 1): 0}
        r, moves, size = catalog(ps, masks, masks, 1)
        self.assertEqual(r[0].count, 2)
        self.assertEqual(r[0].path, (1,))
        with self.assertRaises(OverflowError):
            catalog(ps, masks, masks, 1, limit=1)

    def test_cycle(self):
        with self.assertRaises(ValueError):
            catalog([(0,)], {(0, 0): 0}, {(0, 0): 0}, 0)
