import unittest

from depthroute import frontier


class DepthRoute(unittest.TestCase):
    def test_parallel(self):
        ps = [(-1,), (0,), (1,)]
        w = {(-1, 0): 1, (0, 1): 2, (1, 2): 3}
        self.assertEqual(frontier(ps, w, 3)[0][0].height, 2)
        self.assertEqual(frontier(ps, w, 7)[0], [])
        self.assertEqual(frontier(ps, w, 1)[0], [])

    def test_none(self):
        self.assertEqual(frontier([], {}, 0)[0][0].height, 0)
        self.assertEqual(frontier([(-1,)], {(-1, 0): 0}, 0)[0][0].height, 1)

    def test_limit(self):
        with self.assertRaises(OverflowError):
            frontier([(-1,)], {(-1, 0): 1}, 1, limit=0)
