from fractions import Fraction as Q
from random import Random
import unittest

from frontier import Trace, _ANY, _histories
from learned import Learned, LearnedSupport, _inverse


class LearnedTests(unittest.TestCase):
    def test_inverse(self):
        a = [[Q(0), Q(2)], [Q(3), Q(4)]]
        self.assertEqual(_inverse(a), [[Q(-2, 3), Q(1, 3)], [Q(1, 2), Q(0)]])

    def test_product(self):
        primes = (2, 3, 5, 7, 11, 13, 17, 19)
        g = _histories([[b"0"] + [b"1"] * p for p in primes], 8)
        a = LearnedSupport(g, 8, 1, 2)
        self.assertEqual(a.rounds, 1)
        self.assertEqual(a.queries, 9)
        q = a.restrict([_ANY] * 7 + [1 << 48])
        self.assertEqual(q.count, 128)
        self.assertEqual(q.select(127), b"11111110")

    def test_multiround(self):
        sites = [(b"", b"a"), (b"", b"a"), (b"b",)]
        sites += [(b"", b"a", b"aa")] * 2 + [(b"b",), (b"", b"c", b"cc", b"ccc")]
        p = Learned(sites, 5, 4, cuts=range(1, 7), rank_limit=4, basis_limit=128)
        self.assertEqual((p.paths, p.distinct), (23, 9))
        self.assertGreater(p.support.rounds, 1)
        self.assertLessEqual(max(p.support.widths), 8)
        # Earlier hypotheses can require more space than the final one.
        for rank, basis in [(1, 128), (4, 1), (4, 8)]:
            with self.assertRaises(OverflowError):
                Learned(sites, 5, 4, cuts=range(1, 7), rank_limit=rank, basis_limit=basis)

    def test_witness_and_schedule(self):
        sites = [(b"", b"a"), (b"a", b"aa", b"bb")]
        p = Learned(sites, 2, 5, cuts=[1], rank_limit=4, basis_limit=8)

        def observe(probes):
            for x in probes:
                self.assertEqual(x.text, b"".join(m[j] for m, j in zip(sites, x.choices)))
                yield Trace(((0, 1 << 97, x.text == b"aa"),), x.text)

        texts = [r.trace.label for wave in p.waves(observe, Random(62).randrange)
                 for r in wave]
        self.assertCountEqual(texts, [b"aa", b"bb"])

    def test_epsilon(self):
        p = Learned([], 0, 1, rank_limit=1, basis_limit=1)
        self.assertEqual(p.support.restrict([]).select(0), b"")
        q = LearnedSupport(_histories([], 1), 1, 1, 1).restrict([_ANY])
        self.assertEqual(q.count, 0)
        with self.assertRaises(ValueError):
            q.select(0)


if __name__ == "__main__":
    unittest.main()
