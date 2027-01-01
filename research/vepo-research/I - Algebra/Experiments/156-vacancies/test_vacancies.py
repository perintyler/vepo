import unittest

from vacancies import relocate


class Vacancies(unittest.TestCase):
    def test_swap(self):
        x = {b'a': b'b', b'b': b'a'}
        z = relocate(x, x)
        self.assertEqual((len(z.steps), z.scratch, z.peak), (4, 2, 2))
        z = relocate([*x, b'c'], x)
        self.assertEqual((len(z.steps), z.scratch, z.peak), (3, 0, 0))

    def test_fixed(self):
        x = {p: p for p in [b'a', b'b', b'c']}
        self.assertEqual(relocate(x, x).scratch, 2)
        self.assertEqual(relocate(x, x, low_peak=True).peak, 1)

    def test_many_holes(self):
        x = {b'a': b'b', b'b': b'a'}
        z = relocate([*x, b'c', b'd', b'e'], x)
        self.assertEqual(len(z.steps), 5)
