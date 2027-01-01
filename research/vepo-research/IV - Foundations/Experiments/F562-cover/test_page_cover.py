import unittest
from itertools import product

from page_chains import pack
from page_cover import Chain, inspect, quote
import page_deadline


def triangle():
    return tuple(Chain(1, 1, (h, 1), ((h+1) % 3, 1)) for h in range(3))


class CoverTests(unittest.TestCase):
    def check_tape(self, chains, b, marks, cover=None):
        plan = quote(chains, b, cover=cover)
        seen, ids = {}, []
        batches = []

        def fetch(batch):
            self.assertTrue(batch)
            batches.append(batch)
            answer = {}
            for p, row in batch:
                self.assertEqual(plan.pages[p], row)
                self.assertNotIn(p, ids)
                ids.append(p)
                answer[p] = tuple(site in marks for site in row)
                seen.update(zip(row, answer[p]))
            return answer

        out = inspect(chains, b, fetch, budget=plan.limit, cover=cover)
        self.assertEqual(out.acquired, tuple(ids))
        self.assertEqual(out.batches, len(batches))
        self.assertLessEqual(out.batches, 2)
        self.assertLessEqual(len(ids), plan.limit)
        expected = {(h, i, j) for h, s, i in marks for k, t, j in marks
                    if h == k and s == "A" and t == "B" and i >= j}
        if expected:
            self.assertIn(out.witness, expected)
            h, i, j = out.witness
            self.assertTrue(seen[h, "A", i] and seen[h, "B", j])
            self.assertIsNone(out.cuts)
        else:
            self.assertIsNone(out.witness)
            self.assertEqual(len(out.cuts), len(chains))
            for row in plan.pages:
                for h, s, i in row:
                    if (i >= out.cuts[h]) == (s == "A"):
                        self.assertIs(seen[h, s, i], False)
        return len(ids)

    def test_unequal_and_missing(self):
        for c in (Chain(1, 1), Chain(2, 1, (2, 1)), Chain(1, 1, high=(1, 2)),
                  Chain(2, 1, (1, 2), (2, 1))):
            plan = quote((c,), 2)
            sites = sum(plan.pages, ())
            self.assertEqual(plan.lower, plan.limit)
            worst = max(self.check_tape((c,), 2, set(tape))
                        for tape in self.subsets(sites))
            self.assertEqual(worst, plan.limit)

    @staticmethod
    def subsets(sites):
        for mask in range(1 << len(sites)):
            yield [s for i, s in enumerate(sites) if mask >> i & 1]

    def test_shared_cycle(self):
        chains = triangle()
        plan = quote(chains, 2)
        self.assertEqual((plan.lower, plan.limit), (13, 14))
        # All safe single-sign extremes, one pair of extrema per chain.
        cases = ((), (("A", 3),), (("B", 0),), (("A", 1), ("B", 2)),
                 (("A", 2), ("B", 2)), (("A", 3), ("B", 0)))
        for cover in (None, (1, 2)):
            worst = max(self.check_tape(chains, 2, {(h, s, i) for h, row in enumerate(rows)
                                                   for s, i in row}, cover)
                        for rows in product(cases, repeat=3))
            self.assertEqual(worst, 14)

    def test_path_reuses_old_bytes(self):
        for b in range(2, 11):
            lengths = (3*b-1,) * b
            chains = tuple(Chain(b, b, (h, b-1-h) if 0 < h < b-1 else None,
                                 (h-1, h) if h else (0, b-1)) for h in range(b))
            p = quote(chains, b)
            self.assertEqual(p.pages, pack(lengths, b).pages)
            self.assertEqual(p.lower, p.limit)
            self.assertEqual(p.limit, 4*b-1+(b-1)//2)
            self.assertLess(p.limit, page_deadline.quote(lengths, b, 2).limit)
            self.check_tape(chains, b, set())

    def test_uncovered_partner(self):
        chain = (Chain(1, 1, (1, 1), (2, 1)),)
        self.check_tape(chain, 1, {(0, "B", 0), (0, "A", 0)}, (2,))
        self.check_tape(chain, 1, {(0, "B", 3), (0, "A", 3)}, (1,))

    def test_fail_before_fetch(self):
        for cs, b, cover, budget in (
                ((), 1, None, 20), (triangle(), 1, None, 20),
                (triangle(), 2, (0,), 20), (triangle(), 2, (0, True), 20),
                (triangle(), 2, None, 13), (triangle(), 2, None, True),
                ((Chain(1, 1, (2, 1), (2, 1)),), 2, None, 20),
                ((Chain(1, 1, (0, 0)),), 2, None, 20),
                ((Chain(True, 1),), 2, None, 20)):
            with self.assertRaises(ValueError):
                inspect(cs, b, self.fail, cover=cover, budget=budget)

    def test_bad_reply(self):
        for reply in (lambda batch: {}, lambda batch: {p: (0,)*len(row) for p, row in batch},
                      lambda batch: {p: () for p, row in batch}):
            with self.assertRaises(ValueError):
                inspect(triangle(), 2, reply, budget=14)
