import unittest

from routecover import covers, minimum


class Basis(unittest.TestCase):
    def test_detour(self):
        ps = [(-1,), (0,), (0,), (1, 2), (3,)]
        m = {(-1, 0): 3, (0, 1): 6, (0, 2): 8, (1, 3): 0, (2, 3): 0, (3, 4): 5}
        direct = (-1, 0), (3, 4)
        self.assertEqual(covers(ps, m)[0][direct], 1)
        m[0, 2] = 6
        self.assertNotIn(direct, covers(ps, m)[0])
        self.assertEqual(minimum(covers(ps, m)[0].values())[0], 6)

    def test_triangle(self):
        self.assertEqual(minimum([3, 5, 6])[0], 3)
        with self.assertRaises(OverflowError):
            minimum([3], limit=0)

    def test_unreachable(self):
        self.assertEqual(covers([(), (0,)], {(0, 1): 1})[0], {})
        with self.assertRaises(ValueError):
            minimum([0])
