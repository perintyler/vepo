import unittest
from itertools import combinations, product

from anchor_audit import request
from pilot_audit import assess, plan


def history(n):
    return tuple(f"{i:064x}" for i in range(n))


OPTIONS = dict(labels=1, faults=1, stars=2, max_work=134)


class PilotTests(unittest.TestCase):
    def test_every_table(self):
        h = history(5)
        edges = list(combinations(range(5), 2))
        rules = []
        for bad in range(-1, 5):
            for gap in range(1, 5):
                fixed = sum(1 << j for j, e in enumerate(edges) if bad not in e)
                want = sum(1 << j for j, (a, b) in enumerate(edges) if a < gap <= b)
                rules.append((fixed, want, bad, gap))
        tables = {}
        for t in range(1024):
            hypotheses = frozenset((bad, gap) for fixed, want, bad, gap in rules
                                   if not (t ^ want) & fixed)
            tables[t] = hypotheses
        for pilot in range(5):
            for answers in product(range(2), repeat=4):
                p = plan(h, pilot, answers, **OPTIONS)
                y = list(answers)
                y.insert(pilot, 0)
                implied = sum((y[a] ^ y[b]) << j for j, (a, b) in enumerate(edges))
                supports = {b for b, g in tables[implied]}
                expected = tuple(i for i in range(5) if i in supports and len(supports) > 1)
                self.assertEqual(p.variable, expected)
                self.assertEqual(p.minimum_faults, None if not supports else int(-1 not in supports))
                self.assertEqual(request(h, (pilot,)) + p.follow_up, request(h, p.anchors))
                observed = sum(1 << j for j, e in enumerate(edges) if set(e) & set(p.anchors))
                families = {family for t, family in tables.items()
                            if family and not (t ^ implied) & observed}
                expected = ("inconsistent" if not families else
                            "complete" if len(families) == 1 else "open")
                rest = tuple(y[h.index(a)] ^ y[h.index(b)] for a, b in p.follow_up)
                self.assertEqual(assess(h, pilot, answers, rest, **OPTIONS), expected)
                wrong = (1 - rest[0],) + rest[1:]
                self.assertEqual(assess(h, pilot, answers, wrong, **OPTIONS), "diverged")

    def test_pilot_misleads(self):
        h = history(5)
        y = (1, 1, 1, 0)
        p = plan(h, 0, y, **OPTIONS)
        self.assertEqual((p.anchors, p.predicted_status), ((0, 4), "complete"))
        self.assertEqual(assess(h, 0, y, (1, 1, 1), **OPTIONS), "complete")
        self.assertEqual(assess(h, 0, y, (1, 0, 1), **OPTIONS), "diverged")

    def test_two_local_copies(self):
        h = history(12)
        masks = [(1 << i) - 1 for i in range(12)]
        masks[3], masks[6] = masks[5], masks[8]
        values = dict(zip(h, masks))
        opts = dict(labels=11, faults=2, stars=5, max_work=594)
        for i in range(12):
            answers = tuple(values[a] ^ values[b] for a, b in request(h, (i,)))
            p = plan(h, i, answers, **opts)
            self.assertEqual((p.minimum_faults, p.variable), (2, (3, 4, 6, 7)))
            rest = tuple(values[a] ^ values[b] for a, b in p.follow_up)
            self.assertEqual(assess(h, i, answers, rest, **opts), "complete")

    def test_no_faults(self):
        opts = dict(labels=1, faults=0, stars=1, max_work=34)
        self.assertEqual(assess(history(3), 1, (0, 1), (), **opts), "complete")
        self.assertEqual(assess(history(3), 1, (0, 0), (), **opts), "inconsistent")

    def test_guards(self):
        h = history(5)
        for key, value in (("labels", False), ("stars", 3), ("stars", 1), ("faults", -1),
                           ("faults", False), ("max_work", 133)):
            with self.assertRaises(ValueError):
                plan(h, 0, (0,) * 4, **(OPTIONS | {key: value}))
        for pilot in (False, -1, 5):
            with self.assertRaises(ValueError):
                plan(h, pilot, (0,) * 4, **OPTIONS)
        for bad in ((), (2,) * 4, (False,) * 4, [0] * 4):
            with self.assertRaises(ValueError):
                plan(h, 0, bad, **OPTIONS)
        with self.assertRaises(ValueError):
            plan(h[:-1] + (h[0],), 0, (0,) * 4, **OPTIONS)
        with self.assertRaises(ValueError):
            assess(h, 0, (0,) * 4, (1, 0, -1), **OPTIONS)
