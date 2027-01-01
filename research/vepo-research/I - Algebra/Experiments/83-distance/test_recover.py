"""Recovery from a fixed fraction of bad observations."""

from collections import Counter
import unittest

from once import _emit
from recover import recover_once, sample_bound


class RecoverTests(unittest.TestCase):
    def test_full_cube(self):
        p = [('header',), (0, 'aa', ''), (3, '', 'ab'), (2, 'b', 'a'),
             (1, 'x', 'xyz'), ('end',)]
        work = Counter()
        q = recover_once([1, 0, 2, 3], lambda s: _emit(p, s) if s else 'wrong',
                         range(16), work=work)
        self.assertEqual(work['queries'], 16)
        for m in range(16):
            on = {i for i in range(4) if m >> i & 1}
            self.assertEqual(_emit(q, on), _emit(p, on))

    def test_just_inside(self):
        def oracle(s):
            near = all(i in s for i in (0, 1)) and not any(i in s for i in (2, 3))
            return 'ab' if near else ''.join('ba'[i] for i in range(2) if 1 - i in s)

        q = recover_once(range(4), oracle, range(16))
        self.assertEqual(_emit(q, (0, 1)), tuple('ba'))

    def test_halfway(self):
        def midpoint(s):
            if 0 in s and 1 in s and 2 in s:
                return 'ab'
            return ''.join('ba'[i] for i in range(2) if 1 - i in s)

        with self.assertRaises(ValueError):
            recover_once(range(3), midpoint, range(8))

    def test_repeated_centers(self):
        w = Counter()
        q = recover_once([None], lambda s: b'' if s else b'X', [0, 1] * 10, work=w)
        self.assertEqual(w['queries'], 2)
        self.assertEqual(_emit(q, ()), (88,))
        self.assertEqual(_emit(q, (None,)), ())

    def test_limits(self):
        self.assertEqual(recover_once([], lambda _: (), [0]), ())
        self.assertEqual(sample_bound(8, 1 / 16, .01), 274)
        with self.assertRaises(ValueError):
            sample_bound(3, .125, .05)
        with self.assertRaises(ValueError):
            recover_once([0], lambda _: (), [2])
