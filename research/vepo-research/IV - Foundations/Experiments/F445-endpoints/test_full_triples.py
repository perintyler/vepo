import unittest
from collections import Counter
from itertools import combinations
from random import Random

from edit_index import EditIndex, ReadPlan
from full_triples import _options, _separate, full_triples


def _partitions(sites):
    if not sites:
        yield ()
        return
    for pair in combinations(sites[1:], 2):
        remaining = tuple(i for i in sites[1:] if i not in pair)
        for tail in _partitions(remaining):
            yield ((sites[0], *pair),) + tail


class FullTripleTests(unittest.TestCase):
    def plan(self, width, groups, feedback=True):
        peers = {x: set(g) - {x} for g in groups for x in g}
        batches = []

        def query(batch):
            batches.append(len(batch))
            return tuple(any(y in pool for pool in q.pools for y in peers[q.site])
                         for q in batch)

        plan = full_triples(width, query, feedback=feedback)
        d = width // 3
        self.assertEqual(len(set(plan.slots)), 3 * d)
        self.assertTrue(all(0 <= s < width * d for s in plan.slots))
        displaced = [x for x, c in enumerate(plan.lanes) if x % 3 != c]
        if not displaced:
            expected = 2
        elif len({x % 3 for x in displaced}) < 3 or displaced == list(range(3*d-3, 3*d)):
            expected = 1
        else:
            expected = 0
        self.assertEqual(plan.extra_probes, expected)
        counts = [3*d - 3, len(displaced)] if feedback else [6*d - 6]
        self.assertEqual(batches, [k for k in counts + [expected] if k])

        def parity(slot):
            group, offset = divmod(slot, d)
            h = width // 2
            return (group if group < h else (group - h - offset) % h, offset)

        self.assertEqual(len(set(map(parity, plan.slots))), 3 * d - 2)
        for g in groups:
            self.assertEqual(len({plan.slots[x] // d for x in g}), 3)
            self.assertEqual(len({parity(plan.slots[x]) for x in g}), 3)
        return plan

    def test_exact_follow_up_counts(self):
        for n, counts in ((6, (0, 6, 4)), (9, (66, 178, 36)), (12, (8560, 6264, 576))):
            hist = Counter()
            for groups in _partitions(tuple(range(n))):
                plan = self.plan(n + n % 2, groups)
                hist[plan.extra_probes] += 1
            self.assertEqual(tuple(hist[k] for k in range(3)), counts)

    def test_both_modes_and_recovery(self):
        rng = Random(444)
        for width in range(6, 46, 2):
            d = width // 3
            ids = list(range(3 * d))
            rng.shuffle(ids)
            groups = [ids[i:i+3] for i in range(0, len(ids), 3)]
            plan = self.plan(width, groups)
            self.assertEqual(plan, self.plan(width, groups, False))
            for start in range(d):
                index = EditIndex(width)
                active = []
                for group in groups[start:]:
                    for x in group:
                        index.transition(plan.slots[x], now_changed=True)
                        active.append(plan.slots[x])
                    self.assertEqual(len(ReadPlan(index.first_batch()).addresses), 3*d - 2)
                    self.assertEqual(index.recover(), tuple(sorted(active)))
                for site in reversed(active):
                    index.transition(site, now_changed=False)
                self.assertEqual(index.recover(), ())

    def test_both_ends_of_a_preference_class(self):
        groups = ((0, 3, 2), (6, 9, 5), (1, 4, 7), (8, 10, 11))
        lanes = self.plan(12, groups).lanes
        # Site 6 wins its preference. It cannot share a triple with site 3,
        # but the later loser 9 in the same outer lane can be its partner.
        pairs = _options([0, 6, 7, 11], [1, 3, 9, 10], lanes)
        self.assertIn((6, 3), pairs)
        self.assertFalse(_separate(6, 9, lanes))

    def test_candidates_against_all_pairs(self):
        rng = Random(445)
        for d in range(2, 25):
            sites = list(range(3 * d))
            for _ in range(8):
                rng.shuffle(sites)
                groups = [sites[i:i+3] for i in range(0, len(sites), 3)]
                lanes = self.plan(3*d + d % 2, groups).lanes
                rows = [[x for x, lane in enumerate(lanes) if lane == c] for c in range(3)]
                for center in rows:
                    for outer in rows:
                        if center is outer:
                            continue
                        expected = [x for x in center if any(_separate(x, y, lanes) for y in outer)]
                        pairs = [(x, y) for x, y in _options(center, outer, lanes) if y is not None]
                        self.assertEqual([x for x, _ in pairs], expected[:2])
                        self.assertTrue(all(_separate(x, y, lanes) for x, y in pairs))

    def test_bad_width_or_final_reply(self):
        for width in (True, 4, 7, 12.0):
            with self.assertRaises(ValueError):
                full_triples(width, None)
        for result in ((1, 0), (True,), [True, True]):
            replies = iter(((False, False, False), result))
            with self.assertRaises(ValueError):
                full_triples(6, lambda batch: next(replies))
