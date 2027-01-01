import unittest

from evidence import accepts, apply, then, regular, letter


class Algebra(unittest.TestCase):
    def test_repeat(self):
        f = letter(3, 2, [0], [(0, 1)])
        self.assertIsNone(then(f, f))
        self.assertFalse(regular(f))
        g = letter(3, 2, [0, 1], [(0, 1)])
        self.assertIsNone(then(g, g))
        self.assertTrue(regular(g))

    def test_saturate(self):
        f = letter(2, 1, [], [(0, 1)])
        r = letter(2, 1, [0], [])
        self.assertEqual(then(then(f, r), f), f)
        self.assertEqual(then(then(r, f), r), r)
        self.assertNotEqual(then(f, r), then(r, f))

    def test_two_steps(self):
        p, q, d = (0, 0, 2), (0, 1, 0), (0, 1, 2)
        a = letter(3, 2, [], [(0, 2)])
        b = letter(3, 2, [0], [(0, 1), (1, 2)])
        self.assertTrue(accepts(apply((p, d), then(a, b))))
        self.assertFalse(accepts(apply((q, d), then(a, b))))
