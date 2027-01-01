from fractions import Fraction
from unittest import TestCase

from diversity import Forecast, Menus


class TestDiversity(TestCase):
    def test_aliases_and_holes(self):
        d = Menus([[b"", b"ab", b"ab"], [b"", b"ab", b"cd"]], 2)
        self.assertEqual(d.total, 4)
        self.assertEqual([d.unrank(i) for i in range(4)], [
            ((0, 1), b"ab"), ((0, 2), b"cd"), ((1, 0), b"ab"), ((2, 0), b"ab")])
        for word, count in ((b"ab", 3), (b"cd", 1), (b"d", 0), (b"dc", 0)):
            self.assertEqual(d.multiplicity(word), count)

    def test_constant_score(self):
        d = Menus([[b"x", b"x", b"z", b"z"]], 1)
        args = dict(precision=1, confidence_bits=1)
        self.assertEqual(d.forecast(2, lambda n: 0, max_samples=15, **args),
                         Forecast(15, None))
        self.assertEqual(d.forecast(2, lambda n: 3, max_samples=16, **args),
                         Forecast(16, Fraction(3, 2)))

    def test_unequal_and_degenerate(self):
        d = Menus([[b"", b"x"], [b"", b"x", b"y"]], 1)
        # At batch 3 masses 2/3 and 1/3 give scores 13/9 and 19/9.
        self.assertEqual(d.forecast(3, lambda n: 2, precision=1, confidence_bits=1),
                         Forecast(25, Fraction(13, 9)))
        self.assertEqual(d.forecast(3, lambda n: 1, precision=1, confidence_bits=1),
                         Forecast(18, Fraction(19, 9)))
        self.assertEqual(Menus([], 0).unrank(0), ((), b""))
        self.assertEqual(Menus([], 0).forecast(5, None), Forecast(0, 1))
        self.assertEqual(d.forecast(1, None), Forecast(0, 1))

    def test_invalid(self):
        for sites in ([[]], [["str"]]):
            with self.assertRaises(ValueError):
                Menus(sites, 1)
        d = Menus([[b"", b"xx"]], 1)
        for f in (lambda: d.unrank(0), lambda: d.forecast(3, None),
                  lambda: d.multiplicity("abc"), lambda: d.forecast(0, None),
                  lambda: Menus([], -1)):
            with self.assertRaises(ValueError):
                f()
