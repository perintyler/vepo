import unittest
from itertools import combinations
from random import Random

from edit_index import EditIndex, ReadPlan
from triple_lanes import triple_lanes, triple_slots


def partitions(sites):
    if not sites:
        yield ()
        return
    for pair in combinations(sites[1:], 2):
        rest = tuple(x for x in sites[1:] if x not in pair)
        for tail in partitions(rest):
            yield ((sites[0], *pair),) + tail


class TripleTests(unittest.TestCase):
    def plan(self, groups, feedback):
        n = 3 * len(groups)
        peers = {x: set(g) - {x} for g in groups for x in g}
        batches = []

        def query(batch):
            batches.append(len(batch))
            answers = []
            for x, pools in batch:
                self.assertFalse(any(x in pool for pool in pools))
                answers.append(any(y in pool for pool in pools for y in peers[x]))
            return tuple(answers)

        result = triple_lanes(n, query, feedback=feedback)
        losses = n - sum(len({x % 3 for x in g}) for g in groups)
        expected = (n - 3, losses) if feedback else (2 * n - 6,)
        self.assertEqual(batches, [k for k in expected if k])
        for g in groups:
            self.assertEqual({result[x] for x in g}, {0, 1, 2})
            for x in g:
                if not any(y < x and y % 3 == x % 3 for y in g):
                    self.assertEqual(result[x], x % 3)
        return result

    def test_all_small_partitions(self):
        for n in (3, 6, 9):
            for groups in partitions(tuple(range(n))):
                self.assertEqual(self.plan(groups, True), self.plan(groups, False))

    def test_full_capacity_path(self):
        rng = Random(440)
        for width in range(6, 46, 2):
            d = width // 3
            ids = list(range(3 * (d - 1)))
            rng.shuffle(ids)
            groups = [ids[i:i+3] for i in range(0, len(ids), 3)]
            lanes = self.plan(groups, True)
            slots = triple_slots(width, lanes)
            self.assertEqual(len(set(slots)), len(slots))
            addresses = set()
            for slot in slots:
                g, j = divmod(slot, d)
                left = g if g < width // 2 else (g - width // 2 - j) % (width // 2)
                addresses.add((left, j))
            self.assertEqual(len(addresses), len(slots))
            for group in groups:
                self.assertEqual(len({slots[x] // d for x in group}), 3)
            with self.assertRaises(ValueError):
                triple_slots(width, (0, 1, 2) * d)
            for start in range(len(groups)):
                index = EditIndex(width)
                active = []
                for group in groups[start:]:
                    for x in group:
                        index.transition(slots[x], now_changed=True)
                        active.append(slots[x])
                    plan = ReadPlan(index.first_batch())
                    self.assertEqual(len(plan.addresses), 3 * d - 2)
                    self.assertEqual(index.recover(), tuple(sorted(active)))
                for slot in reversed(active):
                    index.transition(slot, now_changed=False)
                self.assertEqual(index.recover(), ())

    def test_malformed(self):
        for size in (True, 0, 5, 6.0):
            with self.assertRaises(ValueError):
                triple_lanes(size, None)
        with self.assertRaises(ValueError):
            triple_lanes(3, None, feedback=1)
        for answers in ((), [False]*3, (0, 0, 0), (True, False, False)):
            with self.assertRaises(ValueError):
                triple_lanes(6, lambda batch: answers[:len(batch)])
        for lanes in ((), (0, 1), (0, 1, 1), (False, 1, 2), [0, 1, 2]):
            with self.assertRaises(ValueError):
                triple_slots(6, lanes)
        for width in (4, 7, 6.0):
            with self.assertRaises(ValueError):
                triple_slots(width, (0, 1, 2))

    def test_balance_is_not_a_certificate(self):
        lanes = triple_lanes(9, lambda batch: (False,) * len(batch))
        self.assertEqual(lanes, (0, 1, 2) * 3)
        self.assertEqual(len({lanes[x] for x in (0, 3, 6)}), 1)
