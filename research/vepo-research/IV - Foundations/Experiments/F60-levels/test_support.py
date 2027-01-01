import unittest
from random import Random

from frontier import Trace, _ANY, _histories
from support import Distinct, Support, TooManyLevels


class SupportTests(unittest.TestCase):
    def test_epsilon_paths(self):
        g = _histories([(b"", b"")] * 50 + [(b"0", b"0", b"1")], 1)
        a = Support(g, 1, 2, 4)
        self.assertEqual(a.levels, (2**50, 2**51))
        self.assertEqual(a.restrict([_ANY]).count, 2)
        self.assertEqual(a.restrict([1 << 49]).select(0), b"1")
        with self.assertRaises(TooManyLevels):
            Support(g, 1, 1, 4)

    def test_dependent_prefixes(self):
        sites = [(b"", b"0", b"1")] * 3 + [(b"1",)] + [(b"0", b"1")] * 3
        sites += [(b"#",)] + [(b"", b"a")] * 3
        p = Distinct(sites, 8, 5, levels=1, rank_limit=16, cuts=(3, 7))
        self.assertEqual(p.distinct, 120)
        q = p.support.restrict([_ANY] * 8)
        texts = [q.select(i) for i in range(q.count)]
        self.assertEqual(texts, sorted(set(texts)))
        self.assertTrue(all(p.multiplicity(t) == 1 for t in texts))
        with self.assertRaises(OverflowError):
            Distinct(sites, 8, 5, levels=1, rank_limit=2, cuts=(3, 7))

    def test_empty(self):
        for n in [0, 1]:
            g = _histories([], n)
            q = Support(g, n, 1, 1).restrict([_ANY] * n)
            self.assertEqual(q.count, 1 - n)
            with self.assertRaises(ValueError):
                q.select(q.count)
        self.assertEqual(Distinct([], 0, 1, levels=1, rank_limit=1).distinct, 1)
        self.assertEqual(Distinct([], 1, 1, levels=1, rank_limit=1).distinct, 0)

    def test_uniform_discovery(self):
        sites = [(b"", b"a"), (b"a", b"aa", b"bb")]
        p = Distinct(sites, 2, 5, levels=2, rank_limit=6, cuts=[1])
        self.assertEqual((p.paths, p.distinct), (3, 2))
        self.assertEqual(p.support.levels, (1, 2))
        self.assertEqual(p._sample((), lambda n: n-1).text, b"bb")

        def observe(probes):
            for v in probes:
                yield Trace(((1, 1 << 97, v.text == b"aa"),), v.text)

        run = list(p.waves(observe, Random(60).randrange))
        self.assertCountEqual([r.trace.label for wave in run for r in wave],
                              [b"aa", b"bb"])
        with self.assertRaises(TooManyLevels):
            Distinct(sites, 2, 5, levels=1, rank_limit=6, cuts=[1])

    def test_mask_checks(self):
        a = Support(_histories([(b"x",)], 1), 1, 1, 1)
        for bad in ([], [-1], [1 << 256], [False]):
            with self.assertRaises(ValueError):
                a.restrict(bad)


if __name__ == "__main__":
    unittest.main()
