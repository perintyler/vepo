import unittest

from page_chains import inspect, pack


class PageChainsTests(unittest.TestCase):
    def check(self, lengths, b, layout, marks):
        seen = {}
        pages = []

        def fetch(batch):
            reply = {}
            for p, sites in batch:
                self.assertEqual(layout.pages[p], sites)
                self.assertNotIn(p, pages)
                pages.append(p)
                reply[p] = tuple(x in marks for x in sites)
                seen.update(zip(sites, reply[p]))
            return reply

        result = inspect(lengths, b, fetch, budget=layout.limit)
        self.assertEqual(tuple(pages), result.acquired)
        self.assertLessEqual(len(pages), layout.limit)
        pairs = {(h, i, j) for h, n in enumerate(lengths)
                 for i in range(n) for j in range(i+1)
                 if (h, "A", i) in marks and (h, "B", j) in marks}
        if pairs:
            self.assertIn(result.witness, pairs)
            h, i, j = result.witness
            self.assertTrue(seen[h, "A", i] and seen[h, "B", j])
            self.assertIsNone(result.cuts)
        else:
            self.assertIsNone(result.witness)
            self.assertEqual(len(result.cuts), len(lengths))
            for h, cut in enumerate(result.cuts):
                for i in range(lengths[h]):
                    self.assertFalse(seen[h, "B" if i < cut else "A", i])
        return result

    def test_tiny_tapes(self):
        for lengths, b in (((5,), 2), ((1, 4), 3), ((2, 3), 2),
                           ((1, 1), 6), ((2, 1), 1)):
            layout = pack(lengths, b)
            sites = [site for page in layout.pages for site in page]
            self.assertEqual(len(sites), 2*sum(lengths))
            self.assertEqual(len(set(sites)), len(sites))
            self.assertTrue(all(0 < len(page) <= b for page in layout.pages))
            self.assertEqual(len(layout.pages), (len(sites)+b-1)//b)
            worst = 0
            for tape in range(1 << len(sites)):
                marks = {x for i, x in enumerate(sites) if tape >> i & 1}
                result = self.check(lengths, b, layout, marks)
                worst = max(worst, len(result.acquired))
            self.assertEqual(worst, layout.limit)

    def test_shifted_middle(self):
        lengths = (5, 5, 5)
        layout = pack(lengths, 3)
        self.assertEqual((len(layout.pages), layout.limit), (10, 8))
        self.assertEqual(layout.middle, ((0, 3), (1, 4), (0, 3)))
        marks = {(h, side, i + (side == "B")) for h, i in enumerate((0, 1, 0))
                 for side in "AB"}
        result = self.check(lengths, 3, layout, marks)
        self.assertEqual(len(result.acquired), 8)
        self.assertEqual(result.batches, 3)
        for extra in ({(1, "B", 0)}, {(1, "A", 4)}, {(2, "A", 1)}):
            self.check(lengths, 3, layout, marks | extra)

    def test_mixed_boundary(self):
        lengths = (3, 11, 7, 1)
        layout = pack(lengths, 4)
        self.assertEqual(layout.limit, 9)
        for side in "AB":
            for i in range(11):
                self.check(lengths, 4, layout, {(1, side, i), (2, side, i % 7)})

    def test_invalid(self):
        for lengths, b in (((), 2), ((True,), 1), ((2,), 0), ((0,), 1)):
            with self.assertRaises(ValueError):
                pack(lengths, b)
        with self.assertRaises(ValueError):
            inspect((5,)*3, 3, self.fail, budget=7)
        for reply in (None, {0: (1, 0)}, {False: (True, True)}, {1: (True, True)},
                      {0: (True,)}, {0: (True, True), 1: ()}):
            with self.assertRaises(ValueError):
                inspect((1,), 2, lambda batch: reply, budget=1)
