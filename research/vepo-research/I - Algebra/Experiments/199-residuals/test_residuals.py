import unittest

from residuals import advance, check, search, upsets


class Residuals(unittest.TestCase):
    def test_chain(self):
        # Readiness excludes the candidate's own reflexive bit.
        down = (1, 3, 7)
        z = search(down)
        self.assertEqual(z.peak, 2)
        self.assertEqual(z.order, (0, 1, 2))
        self.assertEqual(check(down, z)[0], 1)
        self.assertEqual(advance(upsets(down), {0}, 0), {0, 6})

    def test_cut(self):
        d = (1, 2, 5, 10)
        z = search(d)
        self.assertEqual(z.peak, 2)
        self.assertRaises(ValueError, check, d, z._replace(inside=frozenset()))
        self.assertRaises(ValueError, check, d, z._replace(peak=3))
        self.assertRaises(OverflowError, search, d, 2)

    def test_no_relations(self):
        for d in ((), (1, 2, 4)):
            z = search(d)
            self.assertEqual(z.peak, 1)
            self.assertEqual(check(d, z)[0], 0)
