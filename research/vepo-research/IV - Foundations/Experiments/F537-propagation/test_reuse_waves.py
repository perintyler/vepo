import unittest
from dataclasses import replace

from reuse_waves import inspect, plan


class ReuseWavesTests(unittest.TestCase):
    def test_all_tapes(self):
        for down in ((1,), (1, 2, 4, 8), (15, 10, 12, 8), (1, 3, 7, 15),
                     (5, 10, 4, 8)):
            n = len(down)
            for rounds in (1, 2, 3):
                schedule = plan(down, rounds)
                self.assertTrue(schedule.meets_bound)
                worst = 0
                for tape in range(1 << (2*n)):
                    a, b = tape % (1 << n), tape >> n
                    seen = set()

                    def probe(batch):
                        self.assertTrue(batch)
                        self.assertTrue(seen.isdisjoint(batch))
                        seen.update(batch)
                        return tuple(bool((a if side == "A" else b) & (1 << i))
                                     for side, i in batch)

                    out = inspect(down, schedule, probe, budget=schedule.reads)
                    self.assertEqual(len(seen), out.reads)
                    self.assertLessEqual(out.batches, rounds)
                    worst = max(worst, out.reads)
                    for side, mask, changed in (("A", out.unchanged_a, a),
                                                ("B", out.unchanged_b, b)):
                        self.assertEqual(mask, sum(1 << i for s, i in seen
                                                  if s == side and not changed >> i & 1))
                    pairs = {(i, j) for i, row in enumerate(down)
                             for j in range(n) if row >> j & 1}
                    conflicts = {(i, j) for i, j in pairs if a >> i & b >> j & 1}
                    if conflicts:
                        self.assertIn(out.witness, conflicts)
                    else:
                        self.assertIsNone(out.witness)
                        self.assertTrue(all((out.unchanged_a >> i |
                                             out.unchanged_b >> j) & 1 for i, j in pairs))
                self.assertEqual(worst, schedule.reads)

    def test_forced_after_empty(self):
        down = (1, 3, 7)
        batches = []

        def probe(batch):
            batches.append(batch)
            return tuple(site in {("A", 2), ("B", 1)} for site in batch)

        out = inspect(down, plan(down, 2), probe, budget=4)
        self.assertEqual(batches, [(("A", 2), ("B", 0)), (("B", 1), ("B", 2))])
        self.assertEqual(out.witness, (2, 1))

    def test_width_and_skipped_layers(self):
        down = (1, 2, 7, 15, 31, 3135, 3199, 3263, 263, 519, 1024, 2048)
        self.assertEqual(plan(down, 2).sequential, 17)
        s = plan(down, 10**9)
        self.assertEqual(s.reads, 17)
        out = inspect(down, s, lambda batch: (False,)*len(batch), budget=17)
        self.assertLessEqual(out.reads, 17)

    def test_reject_order_or_stale_schedule(self):
        for down in ((), (True,), (0,), (3, 3), (1, 3, 6), (-1,), (5,)):
            with self.assertRaises(ValueError):
                plan(down, 2)
        down = (1, 3)
        s = plan(down, 2)
        for other in (plan((3, 2), 2), replace(s, reads=2), replace(s, labels=(2, 0))):
            with self.assertRaises(ValueError):
                inspect(down, other, self.fail, budget=4)
        with self.assertRaises(ValueError):
            inspect(down, s, self.fail, budget=2)

    def test_reject_unavailable(self):
        for reply in ((), (False,), (False, 0), [False, False], (True, None)):
            with self.assertRaises(ValueError):
                inspect((1,), plan((1,), 1), lambda batch: reply, budget=2)
