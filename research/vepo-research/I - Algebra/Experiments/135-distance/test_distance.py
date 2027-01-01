from itertools import product
from unittest import TestCase
from distance import bound, instance


class PriceModelTests(TestCase):
    def test_full_cube(self):
        for target in [None, 1]:
            model = instance(2, 1, target)
            winners = {model.encode(a, b) for a in range(4) for b in range(4)
                       if (a^b).bit_count() == 1 or a == b == target}
            vals = {x: model.value(x) for x in product((0, 1), repeat=6)}
            self.assertEqual(min(vals.values()), 0)
            self.assertEqual({x for x in vals if vals[x] == 0}, winners)

    def test_triples(self):
        a, b = instance(3, 2), instance(3, 2, 0)
        self.assertEqual(a.features, b.features)
        self.assertEqual(len(a.features), 7)
        for x, y in product(range(8), repeat=2):
            self.assertEqual(b.value(b.encode(x, y)), ((x^y).bit_count()-2)**2
                             * (x.bit_count()+y.bit_count()))

    def test_validation(self):
        self.assertEqual(bound(2), (20, 7))
        with self.assertRaises(ValueError):
            bound(4)
        with self.assertRaises(ValueError):
            instance(2, 1, 4)
