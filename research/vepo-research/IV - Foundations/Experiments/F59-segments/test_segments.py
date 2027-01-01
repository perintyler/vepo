import unittest
from random import Random

from frontier import Trace
from segments import Segments


class SegmentTests(unittest.TestCase):
    def test_cut_aliases(self):
        sites = [(b"", b"a", b"a"), (b"", b"a")]
        split = Segments(sites, 1, 2, cuts=[1])
        self.assertEqual((split.paths, split.multiplicity(b"a")), (2, 2))
        self.assertEqual(split.multiplicity(b"x"), 0)
        whole = Segments(sites, 1, 2)
        self.assertEqual((whole.cuts, whole.paths), ((), 1))
        self.assertEqual(whole.multiplicity(b"a"), 1)

    def test_limit_and_rank(self):
        sites = [(b"a", b"b")] * 3
        p = Segments(sites, 3, 2)
        self.assertEqual((p.cuts, p.paths, p.offset_paths), ((1, 2), 8, 1))
        with self.assertRaises(OverflowError):
            Segments(sites, 3, 3, cuts=())
        with self.assertRaises(OverflowError):
            Segments(sites, 3, 1)
        with self.assertRaises(ValueError):
            list(p.waves(lambda probes: (), lambda n: n))

    def test_empty(self):
        for sites in [[], [(b"", b"")]]:
            p = Segments(sites, 0, 1)
            self.assertEqual(p.paths, 1)
            self.assertEqual(p.multiplicity(b""), 1)
            self.assertEqual(Segments(sites, 1, 1).paths, 0)
            self.assertEqual(list(Segments(sites, 2, 2).waves(None, None)), [])
        for cuts in [[0], [1], [True]]:
            with self.assertRaises(ValueError):
                Segments([(b"",)], 0, 1, cuts=cuts)

    def test_correlated_offsets(self):
        sites = [(b"", b"a")] + [(b"a",)] * 6 + [(b"", b"a")]
        p = Segments(sites, 7, 2, cuts=range(1, 8))
        self.assertEqual((p.width_product, p.offset_paths, p.paths), (128, 2, 2))

    def test_discover(self):
        sites = [(b"a", b"ab"), (b"bc", b"c"), (b"0", b"1")]
        p = Segments(sites, 4, 3, cuts=[1, 2])
        self.assertEqual((p.paths, p.offset_paths), (4, 2))

        def observe(probes):
            for probe in probes:
                text = b"".join(m[i] for m, i in zip(sites, probe.choices))
                self.assertEqual(text, probe.text)
                yield Trace(((3, 1 << 48, text[3] == 48),), text)

        receipts = [r for wave in p.waves(observe, Random(59).randrange) for r in wave]
        self.assertCountEqual([r.trace.label for r in receipts], [b"abc0", b"abc1"])
        with self.assertRaises(ValueError):
            list(p.waves(lambda probes: [], Random(59).randrange))


if __name__ == "__main__":
    unittest.main()
