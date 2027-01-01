from itertools import product
from unittest import TestCase

from unary import binary, closure, detectable, energy, probe


def chooser(W):
    return lambda scores: max(W, key=lambda x: sum(row[t] for row, t in zip(scores, x)))


class UnaryTests(TestCase):
    def test_obstruction(self):
        y = (1, 0, 1, 0)
        base = [x for x in product(range(2), repeat=5) if energy(x) == 0]
        extra = [x for x in product(range(2), repeat=5) if energy(x, y) == 0]
        self.assertEqual(set(extra), set(base) | {(*y, 1)})
        self.assertEqual(max(extra, key=probe), (*y, 1))
        self.assertEqual(detectable([1, -1, 1, -1, 0]), y)
        self.assertIsNone(detectable([1, -1, 1, -1, -1]))

    def test_closure(self):
        w = [(1, 0), (1, 2), (3, 2)]
        count, ok = closure([5, 4], chooser(w))
        self.assertEqual([x for x in product(range(5), range(4)) if ok(x)], w)
        self.assertLessEqual(count, 8)

    def test_binary(self):
        w = [(0, 0), (1, 0), (0, 1)]
        _, ok = binary([2, 2], chooser(w))
        self.assertFalse(ok((1, 1)))
        self.assertTrue(all(ok(x) for x in w))
        self.assertTrue(binary([], chooser([()]))[1](()))
        self.assertFalse(binary([2], chooser([(1,)]))[1]((0,)))

    def test_promises(self):
        even = [x for x in product(range(2), repeat=3) if sum(x) % 2 == 0]
        _, ok = binary([2]*3, chooser(even))
        self.assertTrue(ok((1, 1, 1)))
