import unittest
from math import comb

from certify import certify
from reads import Source
from witness import Probe
from witness_plan import plan


class WitnessPlanTest(unittest.TestCase):
    def test_star(self):
        offers = tuple((0, i) for i in range(1, 5)) + (None,)
        prices = (2,) * 5
        root = plan(prices, offers, budget=1)
        self.assertEqual(root.net, 0)
        self.assertGreaterEqual(root.upper, 1)
        exact = plan(prices, offers, budget=63)
        self.assertEqual((exact.net, exact.upper, exact.price, exact.reads), (1, 1, 8, 16))
        self.assertEqual(len(exact.row_caps), 3)

    def test_tied_cut(self):
        offers = ((0, 1),) * 4
        p = plan((2, 2), offers, budget=1)
        self.assertEqual((p.net, p.upper), (2, 3))
        p = plan((2, 2), offers)
        self.assertEqual(p.net, p.upper)
        self.assertEqual(p.providers, (0, 1))

    def test_empty(self):
        for n in (1, 2, 128):
            p = plan((), (None,) * n)
            self.assertEqual((p.net, p.upper, p.reads), (0, 0, n * n))
        p = plan((0, 0), ((0, 1),) * 128)
        self.assertEqual(p.net, comb(128, 2))
        self.assertEqual(p.upper, p.net)
        self.assertEqual(plan((10**9, 0), ((1, 0),) * 128).upper, 0)

    def test_verified_rows(self):
        # The synthetic all-clean observer establishes each offered row cap
        # because just one expectation per row differs.
        panel = tuple(tuple(Probe(Source("a" * 64, f"s{i}_{j}.py"), j == i)
                            for j in range(6)) for i in range(6))
        p = plan((1, 1, 1), ((0, 1), (1, 2), (0, 2), None, None, None))
        c = certify(panel, row_caps=p.row_caps,
                    inspect=lambda delta, paths: dict.fromkeys(paths, False))
        self.assertEqual(c.limit, p.reads)
        self.assertEqual(c.columns, tuple(range(6)))

    def test_invalid(self):
        for prices, offers in (((1,), ((0, 0),)), ((), ()), ((True,), (None,)),
                               ((1,), ((0, 1),)), ((0, 1), ((False, 1),)),
                               ((-1,), (None,)), ((1, 2), ([0, 1],))):
            with self.assertRaises(ValueError):
                plan(prices, offers)
        for budget in (0, -1, True, 1024):
            with self.assertRaises(ValueError):
                plan((), (None,), budget=budget)
