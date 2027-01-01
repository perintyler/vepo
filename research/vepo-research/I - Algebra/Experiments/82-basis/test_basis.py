"""Black-box order learning for independent changes."""

from collections import Counter
from itertools import product
import unittest

from basis import learn_once
from once import _emit


class BasisTests(unittest.TestCase):
    def check(self, plan):
        names = tuple(reversed([g[0] for g in plan if len(g) == 3]))
        work = Counter()
        q = learn_once(names, lambda s: _emit(plan, s), work=work)
        self.assertLessEqual(work['queries'], 6 * len(names) + 2)
        for v in product((0, 1), repeat=len(names)):
            on = {n for n, b in zip(names, v) if b}
            self.assertEqual(_emit(plan, on), _emit(q, on))
        return work

    def test_mixed(self):
        self.check([('abc',), (None, 'bar', ''), (2, 'x', 'ab'),
                    ('n', 'de', 'ef'), (3, 'ab', 'ab'), ('suffix',)])

    def test_ambiguous(self):
        p = [(i, '', w) for i, w in enumerate(('ab', 'a', 'b', 'ab'))]
        q = [p[3], p[1], p[2], p[0]]
        self.assertNotEqual(_emit(p, (0, 1)), _emit(q, (0, 1)))
        for i in range(4):
            self.assertEqual(_emit(p, set(range(4)) - {i}), _emit(q, set(range(4)) - {i}))
        self.check(p)
        self.check(q)

    def test_constant(self):
        self.check([])
        self.check([(b'prefix',)])
        self.check([('p', '', ''), ('r', 'a', 'a')])

    def test_groups(self):
        w = self.check([(i, (), (i,)) for i in range(9)])
        self.assertLess(w['queries'], 1 + 9 + 36)
        self.assertEqual(self.check([(i, '', 'xy' * i) for i in range(9)])['queries'], 10)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            learn_once(('x', 'x'), lambda _: ())
