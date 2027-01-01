import unittest

from page_chains import pack
from page_deadline import inspect, quote


class DeadlineTests(unittest.TestCase):
    def exercise(self, lengths, b, waves, changed):
        layout = pack(lengths, b)
        bounds = quote(lengths, b, waves)
        physical = []
        known = {}

        def fetch(batch):
            reply = {}
            for p, row in batch:
                self.assertNotIn(p, physical)
                self.assertEqual(layout.pages[p], row)
                physical.append(p)
                reply[p] = tuple(site in changed for site in row)
                known.update(zip(row, reply[p]))
            return reply

        r = inspect(lengths, b, waves, fetch, budget=bounds.limit)
        self.assertEqual(r.acquired, tuple(physical))
        self.assertLessEqual(len(physical), bounds.limit)
        self.assertLessEqual(r.batches, waves)
        pairs = {(h, i, j) for h, side, i in changed if side == "A"
                 for j in range(i+1) if (h, "B", j) in changed}
        if pairs:
            self.assertIn(r.witness, pairs)
            h, i, j = r.witness
            self.assertTrue(known[h, "A", i] and known[h, "B", j])
        else:
            self.assertIsNone(r.witness)
            self.assertEqual(len(r.cuts), len(lengths))
            for h, cut in enumerate(r.cuts):
                for i in range(lengths[h]):
                    self.assertFalse(known[h, "B" if i < cut else "A", i])
        return r

    def test_tapes(self):
        for lengths, b in (((4,), 1), ((4,), 3), ((1, 3), 2), ((2, 2), 5)):
            sites = sum(pack(lengths, b).pages, ())
            for waves in (1, 2, 3, 4):
                for tape in range(1 << len(sites)):
                    marks = {v for i, v in enumerate(sites) if tape >> i & 1}
                    self.exercise(lengths, b, waves, marks)

    def test_three_waves(self):
        for b in (3, 4, 9):
            shape = (3*b-1,)*b
            bounds = quote(shape, b, 3)
            self.assertEqual(bounds.storage, 6*b-2)
            self.assertEqual(bounds.limit, 4*b-1)
            self.assertEqual(bounds.limit, bounds.unrestricted)
            layout = pack(shape, b)
            marks = {(h, "A", hi-1) for h, (_, hi) in enumerate(layout.middle)}
            result = self.exercise(shape, b, 3, marks)
            self.assertEqual(result.batches, 3)
            self.assertEqual(len(result.acquired), bounds.limit)

    def test_last_closure(self):
        for i in range(15):
            # Five aligned chunks at capacity three. Both directions can
            # require a final equal-index probe after an initial empty peel.
            out = self.exercise((15,), 3, 3, {(0, "A", i), (0, "B", i)})
            if 3 <= i < 12:
                self.assertEqual(out.batches, 3)
        self.exercise((15,), 3, 3, {(0, "A", 6), (0, "B", 7)})

    def test_shared_tail(self):
        lengths = (3, 11, 7, 1, 24)
        for i in range(11):
            for side in "AB":
                other = "B" if side == "A" else "A"
                marks = {(1, side, i), (2, other, i % 7), (4, side, i)}
                self.exercise(lengths, 4, 3, marks)

    def test_unavailable(self):
        for w in (0, True, -1):
            with self.assertRaises(ValueError):
                quote((9,), 2, w)
        with self.assertRaises(ValueError):
            inspect((8,)*3, 3, 3, self.fail, budget=10)
        for answer in (None, {}, {False: (True,)}, {0: (1, 0)}, {0: (True,)}):
            with self.assertRaises(ValueError):
                inspect((1,), 2, 1, lambda batch: answer, budget=1)
