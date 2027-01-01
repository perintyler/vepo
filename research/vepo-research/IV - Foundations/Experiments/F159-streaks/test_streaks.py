from dataclasses import replace
from itertools import product
import unittest

from reads import Source
from streaks import Split, batches, replay, run


def panel(n):
    return tuple(Source("a" * 64, f"file_{i}.py") for i in range(n))


def fixture(values):
    calls = []
    lookup = {s.path: v for s, v in zip(panel(len(values)), values)}

    def inspect(delta, paths):
        calls.extend(paths)
        return {path: lookup[path] for path in reversed(paths)}

    return inspect, calls


def serial(bits):
    out = []
    k = 0
    for b in bits:
        k = k + 1 if b else 0
        out.append(k)
    return tuple(out)


class StreakTests(unittest.TestCase):
    def test_prices(self):
        self.assertEqual(batches(16, 1), ())
        self.assertEqual(batches(16, 5), (1, 1, 2, 6))
        self.assertEqual(batches(7, 3), (2, 4))
        for d, r in ((True, 1), (0, 1), (4, 0), (4, 33)):
            with self.assertRaises(ValueError):
                batches(d, r)

    def test_repair_and_tail(self):
        bits = tuple(i not in (3, 7, 11) for i in range(1, 16))
        sources = panel(15)
        check, calls = fixture(bits)
        result = run(sources, 4, 14, 2, inspect=check)
        self.assertEqual(result.split, Split(sources, 4, (3, 7, 11)))
        self.assertEqual(len(result.probes), 2)
        self.assertEqual(result.waves[-1], (6, 10, 14))
        self.assertEqual(result.streaks, serial(bits))
        self.assertCountEqual(calls, [s.path for s in sources])
        self.assertEqual(replay(sources, 4, result.split, inspect=check).streaks,
                         result.streaks)
        bad = replace(result.split, cuts=(3, 7, 10, 11))
        check, calls = fixture(bits)
        with self.assertRaisesRegex(ValueError, "unverified reset"):
            replay(sources, 4, bad, inspect=check)
        self.assertEqual(len(calls), 4)

    def test_exhaustive_complete_budget(self):
        n = 6
        sources = panel(n)
        for bits in product((False, True), repeat=n):
            for t in range(1, n+1):
                check, calls = fixture(bits)
                result = run(sources, t, n-1, 3, inspect=check)
                self.assertEqual(result.streaks, serial(bits))
                self.assertEqual(len(calls), len(set(calls)))
                self.assertEqual(len(calls), n)
                self.assertLessEqual(len(result.probes), 3)
                self.assertEqual(result.split is not None, max(serial(bits[:-1])) < t)
                if result.split is not None:
                    self.assertLessEqual(len(result.waves), t)

    def test_short_budget(self):
        s = panel(9)
        check, _ = fixture([False]*9)
        r = run(s, 3, 1, 1, inspect=check)
        self.assertIsNone(r.split)
        self.assertFalse(r.probes)
        self.assertEqual(len(r.waves), 9)
        r = run(s, 3, 2, 1, inspect=check)
        self.assertEqual(r.split.cuts, (3, 6))
        self.assertEqual(r.probes, ((2, 5),))
        check, _ = fixture([True]*9)
        r = run(s, 3, 2, 2, inspect=check)
        self.assertIsNone(r.split)
        self.assertEqual(sum(map(len, r.probes)), 2)
        self.assertEqual(r.streaks[-1], 9)

    def test_reject_before_access(self):
        s = panel(5)
        a = Split(s, 2, (2, 4))
        for bad in (None, replace(a, deadline=3), replace(a, sources=s[::-1]),
                    *(replace(a, cuts=c) for c in ((1, 2), (3,), (1, 3, 3),
                                                    (True, 3), (2, 4, 5), [2, 4]))):
            with self.assertRaises(ValueError):
                replay(s, 2, bad, inspect=lambda *_: self.fail())
        for bad in ((s[0], s[0]), (Source("main", "a.py"),),
                    (Source(s[0].delta, "../a.py"),)):
            with self.assertRaises(ValueError):
                run(bad, 1, 0, 1, inspect=lambda *_: self.fail())

    def test_bound_to_id_and_name(self):
        s = tuple(Source(k * 64, "a.py") for k in "abc")
        calls = []

        def inspect(delta, paths):
            calls.append(delta)
            return {"a.py": delta != s[1].delta}

        r = run(s, 2, 1, 2, inspect=inspect)
        self.assertEqual(r.streaks, (1, 0, 1))
        self.assertCountEqual(calls, [v.delta for v in s])
        for value in ({"a.py": 0}, {"b.py": False}, {}):
            with self.assertRaises(ValueError):
                run(s, 2, 1, 2, inspect=lambda *_: value)

    def test_single(self):
        r = run(panel(1), 1, 0, 1, inspect=fixture([True])[0])
        self.assertEqual(r.split.cuts, ())
        self.assertEqual(r.streaks, (1,))
