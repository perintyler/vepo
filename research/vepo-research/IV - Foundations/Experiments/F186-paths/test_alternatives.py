from itertools import product
import unittest

from alternatives import Probe, Rejected, Source, advise, limits, verify


DELTA = "b" * 64


def panel(n):
    return tuple(tuple(Probe(Source(DELTA, f"p{i}{j}.py")) for j in range(4))
                 for i in range(n))


class AlternativesTest(unittest.TestCase):
    def test_all_hints(self):
        for n in (1, 2):
            paths = panel(n)
            for labels in product(tuple(product((False, True), repeat=4)), repeat=n):
                truth = tuple((a and b) or (c and d) for a, b, c, d in labels)
                faults = {p.source.path: not bit for row, bits in zip(paths, labels)
                          for p, bit in zip(row, bits)}

                def inspect(delta, names):
                    self.assertEqual(delta, DELTA)
                    self.assertTrue(seen.isdisjoint(names))
                    seen.update(names)
                    self.assertLessEqual(len(seen), cap)
                    return {k: faults[k] for k in names}

                for waves in range(1, 5):
                    cap, width = limits(n, waves)
                    selected = advise(labels, waves)
                    accepted = set()
                    for bits in product("01", repeat=width):
                        hint = "".join(bits)
                        seen = set()
                        try:
                            result = verify(paths, waves, hint, inspect)
                        except Rejected:
                            continue
                        self.assertEqual(result.passed, truth)
                        self.assertLessEqual(len(result.batches), waves)
                        self.assertEqual(sum(map(len, result.batches)), len(seen))
                        accepted.add(hint)
                    self.assertIn(selected, accepted)

    def test_aliases(self):
        s = Source(DELTA, "same.py")
        other = Source("c" * 64, s.path)
        row = (Probe(s, True), Probe(s)) * 2
        calls = []

        def inspect(delta, names):
            calls.append((delta, names))
            return {k: delta == DELTA for k in names}

        result = verify((row, (Probe(other),) * 4), 1, "", inspect)
        self.assertEqual(result.passed, (False, True))
        self.assertEqual(result.sources, 2)
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(result.batches[0]), 8)

    def test_reject_before_overflow(self):
        seen = []

        def inspect(delta, names):
            seen.extend(names)
            return {k: k.endswith(("1.py", "3.py")) for k in names}

        with self.assertRaises(Rejected):
            verify(panel(1), 4, "0", inspect)
        self.assertEqual(len(seen), 3)

    def test_invalid(self):
        for hint in ("0", "a1", 0, "110"):
            with self.assertRaises(Rejected):
                verify(panel(1), 2, hint, None)
        for answer in ({}, {"a": True}, None):
            with self.assertRaises(ValueError):
                verify(panel(1), 1, "", lambda d, p: answer)
        with self.assertRaises(ValueError):
            verify(panel(1), 1, "", lambda d, p: dict.fromkeys(p, 0))
        with self.assertRaises(ValueError):
            verify(((Probe(Source(DELTA, "../x.py")),) * 4,), 1, "", None)
        for bad in ((), ((True,),), ((0,) * 4,)):
            with self.assertRaises(ValueError):
                advise(bad, 3)
        for bad in (0, 5, True):
            with self.assertRaises(ValueError):
                limits(1, bad)

    def test_chunking(self):
        sizes = []

        def inspect(delta, names):
            sizes.append(len(names))
            return dict.fromkeys(names, False)

        result = verify(panel(17), 1, "", inspect)
        self.assertEqual(sizes, [64, 4])
        self.assertEqual(result.passed, (True,) * 17)
