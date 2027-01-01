from collections import Counter
import unittest

from fringe import Children, bounded
from test_shape import check, A, B


class Bounded(unittest.TestCase):
    def test_stale(self):
        z = bounded({}, {b'x', b'y', b'z'}, lambda _: [b'w'], Counter())
        self.assertTrue(check(z, {}, {b'x', b'y', b'z'}, {b'w/v': B}))
        for t in [{b'w/v': B, b'x': A}, {b'y/r': B}]:
            self.assertFalse(check(z, {}, {b'x', b'y', b'z'}, t))

    def test_list(self):
        d = Children()
        for q in [b'a', b'b', b'c', b'd', b'b/v']:
            d.update(q, True)
        for q in [b'c', b'd', b'a']:
            d.update(q, False)
        self.assertEqual(list(d(b'')), [b'b'])
        self.assertEqual(list(d(b'b')), [b'b/v'])
        for q in [b'b/v', b'b']:
            d.update(q, False)
        self.assertFalse(d.head or d.links)

    def test_stop(self):
        def endless(_):
            i = 0
            while True:
                yield str(i).encode()
                i += 1
        stats = Counter()
        z = bounded({}, {b'a'}, endless, stats)
        self.assertEqual(z.size({}), 1)
        self.assertEqual(stats['visits'], 3)
