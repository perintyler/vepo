import unittest
from itertools import accumulate

from reads import Source
from summaries import Index, plan
from witness import Probe


def probe(i, expected=False, digit="b"):
    return Probe(Source(digit * 64, f"p{i}.py"), expected)


def clean(delta, names):
    return dict.fromkeys(names, False)


class SummaryTest(unittest.TestCase):
    def test_partitions(self):
        for q in (1, 2, 3, 5):
            for h in (1, 2, 5, 11, 23):
                n = q * h
                for mode in ("interval", "rotate"):
                    p = plan(n, q, mode)
                    self.assertEqual(len(p.reads), n + 1)
                    for end, ids in enumerate(p.reads):
                        self.assertLessEqual(len(ids), q)
                        self.assertEqual(sorted(i for j in ids for i in p.records[j]),
                                         list(range(end)))
                    for support in p.records:
                        self.assertEqual(len({i % h for i in support}), len(support))
                    self.assertEqual(p.memberships, sum(map(len, p.records)))
                    self.assertEqual(p.peak, max(map(len, p.writes)))
                    if mode == "interval":
                        self.assertEqual(p.peak, h)
                        self.assertEqual(p.memberships, q * h * (h + 1) // 2)

    def test_choice(self):
        self.assertEqual(plan(4, 2).mode, "interval")
        big = plan(128, 2)
        self.assertEqual(big.mode, "rotate")
        self.assertLess(big.peak, 64)
        self.assertLess(big.memberships, 64 * 65)

    def test_record_writes(self):
        panel = tuple(probe(i % 13, i % 3 == 0) for i in range(84))
        for mode in ("interval", "rotate"):
            index = Index(panel, 2, mode, clean)
            self.assertEqual(index.initial_sources, 13)
            edited = {i: probe(i, not p.expected_fault) for i, p in enumerate(panel)}
            receipt = index.replace(edited)
            self.assertEqual(receipt.writes, index.layout.memberships)
            self.assertEqual(len(receipt.waves), 42)
            for wave in receipt.waves:
                writes = [j for i in wave for j in index.layout.writes[i]]
                self.assertEqual(len(writes), len(set(writes)))
            truth = list(accumulate((p.expected_fault for p in edited.values()), initial=0))
            self.assertEqual(list(map(index.prefix, range(85))), truth)
            self.assertEqual(index.replace(edited).writes, 0)
            self.assertEqual(index.replace({}).waves, ())

    def test_failed_read_retry_and_restore(self):
        panel = tuple(probe(i, bool(i % 2)) for i in range(4))
        fail = True
        calls = []

        def reader(delta, names):
            calls.append(delta[0])
            if fail and delta.startswith("e"):
                raise RuntimeError("read failed")
            return clean(delta, names)

        index = Index(panel, 2, "rotate", reader)
        edits = {0: probe(0, True, "c"), 2: probe(0, True, "e")}
        with self.assertRaises(RuntimeError):
            index.replace(edits)
        self.assertEqual(calls, ["b", "c", "e"])
        self.assertEqual(index.panel, panel)
        self.assertEqual(list(map(index.prefix, range(5))), [0, 0, 1, 1, 2])
        fail = False
        self.assertEqual(index.replace(edits).waves, ((0, 2),))
        self.assertEqual(list(map(index.prefix, range(5))), [0, 1, 2, 3, 4])
        index.replace({i: panel[i] for i in edits})
        self.assertEqual(index.panel, panel)
        self.assertEqual(list(map(index.prefix, range(5))), [0, 0, 1, 1, 2])

    def test_inputs_and_aliases(self):
        for n, q in ((7, 3), (0, 1), (1, 0), (1025, 1), (2, True)):
            with self.assertRaises(ValueError):
                plan(n, q)
        index = Index((probe(0), probe(0, True)), 2, inspect=clean)
        self.assertEqual(index.prefix(2), 1)
        for bad in (-1, 3, False):
            with self.assertRaises(ValueError):
                index.prefix(bad)
        for bad in ({1: Probe(Source("b" * 64, "../a.py"))}, {1: probe(0, 0)}, {2: probe(2)}, {0: None}):
            with self.assertRaises(ValueError):
                index.replace(bad)
        with self.assertRaises(ValueError):
            Index(index.panel, 1, inspect=lambda d, p: {})
