from itertools import product
from unittest import TestCase

from hidden import learn
from staircase import evaluate


def recover(winners, degree):
    return learn([2]*len(winners[0]), degree, lambda p: max(winners, key=lambda x: evaluate(p, x)))


class HiddenTests(TestCase):
    def test_missing_corner(self):
        cube = list(product(range(2), repeat=4))
        self.assertEqual(len(recover(cube, 4).blocks), 4)
        z = recover(cube[:-1], 4)
        self.assertEqual(z.blocks, ((0, 1, 2, 3),))
        self.assertFalse(z.accepts(cube[-1]))
        self.assertTrue(all(z.accepts(x) for x in cube[:-1]))
        # Violating the promise can hide the only forbidden point.
        self.assertTrue(recover(cube[:-1], 3).accepts(cube[-1]))

    def test_independent(self):
        w = [(a, a, b, b) for a, b in product(range(2), repeat=2)]
        z = recover(w, 2)
        self.assertEqual(z.blocks, ((0, 1), (2, 3)))
        self.assertFalse(z.accepts((0, 1, 0, 0)))
        self.assertFalse(z.accepts((0, 0)))

    def test_fixed(self):
        z = recover([(1, 0, 1)], 1)
        self.assertEqual(len(z.blocks), 3)
        self.assertFalse(z.accepts((1, 1, 1)))
        self.assertTrue(recover([()], 1).accepts(()))
        with self.assertRaises(ValueError):
            recover([()], 0)
