from random import Random
from unittest import TestCase

from frontier import Trace, waves


class TestFrontier(TestCase):
    def test_ordered_masks(self):
        sites = [[b"", b"a", b"a"], [b"b", b"ab", b"a", b"ba"], [b"", b"x"]]

        def one(p):
            x, y = p.text
            tests = [(1, 1 << 120, y == 120), (1, 1 << 120, y == 120)]
            if y != 120:
                tests.append((0, 1 << 97, x == 97))
            return Trace(tuple(tests), (y == 120, x == 97 if y != 120 else None))

        for limit in (None, 100):
            batches = list(waves(sites, 2, lambda ps: map(one, ps), Random(54).randrange,
                                 text_limit=limit))
            found = [r for batch in batches for r in batch]
            self.assertEqual(len(found), 3)
            self.assertEqual({r.trace.label for r in found},
                             {(True, None), (False, False), (False, True)})
            for r in found:
                js = r.probe.choices
                self.assertEqual(len(js), len(sites))
                self.assertEqual(r.probe.text, b"".join(m[j] for m, j in zip(sites, js)))

    def test_empty_and_holes(self):
        for limit in (None, 1):
            self.assertEqual(list(waves([[b"", b"xx"]], 1, None, None, text_limit=limit)), [])
            out = list(waves([], 0, lambda ps: [Trace((), 0)], lambda n: 0, text_limit=limit))
            self.assertEqual(out[0][0].probe.choices, ())

    def test_rank_law(self):
        sites = [[b"a", b"ab", b"y"], [b"bc", b"c"]]
        for limit, total in ((None, 3), (32, 2)):
            draws = []

            def choose(n):
                draws.append(n)
                return n - 1

            def observe(ps):
                return [Trace(((0, 1 << 97, p.text[0] == 97),), None) for p in ps]

            result = list(waves(sites, 3, observe, choose, text_limit=limit))
            self.assertEqual(draws[0], total)
            self.assertEqual([len(batch) for batch in result], [1, 1])

    def test_limits_and_replies(self):
        sites = [[b"a", b"b"]]
        with self.assertRaises(OverflowError):
            list(waves(sites, 1, None, None, text_limit=1))
        for reply in ([], [None], [Trace(((1, 0, False),), 0)],
                      [Trace(((0, 1 << 256, False),), 0)], [Trace(((0, 0, True),), 0)]):
            with self.assertRaises(ValueError):
                list(waves(sites, 1, lambda ps: reply, lambda n: 0))
        it = iter([[Trace(((0, 1 << 97, True),), 1)], [Trace((), 2)]])
        with self.assertRaises(ValueError):
            list(waves(sites, 1, lambda ps: next(it), lambda n: 0))
        with self.assertRaises(ValueError):
            list(waves(sites, 1, None, lambda n: n))
