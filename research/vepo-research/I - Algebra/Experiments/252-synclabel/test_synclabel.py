import unittest

from synclabel import color, forbidden, graph, seek, synthesize


class Static(unittest.TestCase):
    def test_vacuous(self):
        self.assertEqual(synthesize([], {})[:2], ({}, []))

    def test_fan(self):
        ps = [(-1,), (-1,), (0, 1), (2,), (2,), (3, 4)]
        masks = dict(zip([(i, j) for j, row in enumerate(ps) for i in row],
                         [1, 2, 5, 6, 1, 2, 9, 10]))
        labels, clique, stats = synthesize(ps, masks)
        self.assertEqual((stats[-1], len(clique)), (2, 2))
        self.assertEqual(forbidden(ps, masks)[0], forbidden(ps, labels)[0])

    def test_odd_cycle(self):
        adj = [(1 << ((i+1) % 5)) | (1 << ((i-1) % 5)) for i in range(5)]
        clique, colors = color(adj)
        self.assertEqual((len(clique), len(set(colors))), (2, 3))
        self.assertIsNone(seek(adj, colors)[0])
