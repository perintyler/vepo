from unittest import TestCase

from trace_pairs import Cell, discover


class TestTracePairs(TestCase):
    def trial(self, n, cells, possible):
        batches = []

        def observe(points):
            batches.append(points)
            return [next(c for c in cells if x & c.mask == c.value) for x in points]

        found = discover(n, observe, possible=possible)
        self.assertCountEqual(found, cells)
        self.assertEqual(sum(map(len, batches)), len(cells))
        return batches

    def test_parity_and_unknown(self):
        d = 12
        cells = [Cell((2 << j) - 1, (1 << j) - 1, j) for j in range(d)]
        cells.append(Cell((1 << d) - 1, (1 << d) - 1, d))
        self.assertEqual(len(self.trial(d, cells, lambda k: k % 2)), 7)
        self.assertEqual(len(self.trial(d, cells, lambda k: True)), 13)

    def test_irreducible(self):
        cells = [Cell(7, 0, "000"), Cell(7, 7, "111"), Cell(3, 1, "*01"),
                 Cell(5, 4, "1*0"), Cell(6, 2, "01*")]
        self.assertEqual(len(self.trial(3, cells, lambda k: k == 5)), 3)
        self.assertEqual(self.trial(0, [Cell(0, 0, None)], lambda k: True), [(0,)])

    def test_invalid(self):
        bad = [None, Cell(4, 0, 1), Cell(0, 1, 1), Cell(-1, 0, 1), Cell(1, 1, 2)]
        for reply in bad:
            with self.assertRaises(ValueError):
                discover(2, lambda points: [reply])
        with self.assertRaises(ValueError):
            discover(1, lambda points: [])
        with self.assertRaises(ValueError):
            discover(2, lambda points: [Cell(0, 0, None)] * len(points),
                     possible=lambda k: k == 2)
        with self.assertRaises(ValueError):
            discover(1, lambda points: [Cell(1, points[0], 0)], possible=lambda k: k == 1)
        with self.assertRaises(ValueError):
            discover(-1, None)
