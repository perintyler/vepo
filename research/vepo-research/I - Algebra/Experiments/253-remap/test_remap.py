import unittest

from conditional import frontier
from remap import compile_routes


class Compile(unittest.TestCase):
    def test_empty(self):
        model = compile_routes([], {}, {}, 0, {})
        self.assertEqual(model.decode(model.lift(())), ())
        self.assertEqual(frontier(*model.args())[0][0].span, 0)
        self.assertEqual(frontier(*compile_routes([], {}, {}, 1, {}).args())[0], [])

    def test_diamond(self):
        ps = [(-1,), (-1,), (0, 1)]
        m = {(-1, 0): 1, (-1, 1): 1, (0, 2): 0, (1, 2): 0}
        w = dict(zip(m, (2, 1, 0, 0)))
        labels = dict(zip(m, (1, 2, 0, 0)))
        self.assertEqual(frontier(ps, labels, w, 1)[0][0].work, 2)
        model = compile_routes(ps, m, w, 1, labels)
        s = frontier(*model.args())[0][0]
        self.assertEqual((s.work, model.decode(s.path)), (1, (1, 2)))

    def test_reject(self):
        ps = [(-1,), (0,)]
        m = {(-1, 0): 1, (0, 1): 1}
        bad = {(-1, 0): 1, (0, 1): 2}
        with self.assertRaises(ValueError):
            compile_routes(ps, m, m, 1, bad)
        with self.assertRaises(ValueError):
            compile_routes(ps, bad, m, 3, m)
