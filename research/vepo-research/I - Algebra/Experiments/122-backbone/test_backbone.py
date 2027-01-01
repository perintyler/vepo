"""Support and independence for globally optimal phase assignments."""

import unittest

from backbone import freedom
from undo import History
from waves import schedule


class ProjectionTests(unittest.TestCase):
    def test_pair(self):
        z = schedule(History(2, [(0, 1)]), [0, 1], [])
        r = freedom(z, 3)
        self.assertEqual(r.choices, ((0, 1), (1, 2)))
        self.assertEqual((r.count, r.volume, r.menus), (3, 2, 2))

    def test_correlation(self):
        atoms = [(1, 2), (1, 3), (2, 3), (2, 4), (3, 4), (3, 4)] + [(0, 4)]*7
        r = freedom(schedule(History(5, atoms), range(5), []), 2)
        self.assertEqual((r.count, r.volume, r.menus), (4, 2, 3))
        for scope, rows in r.bags:
            self.assertEqual(sum(c for _, c in rows), r.count)

    def test_components(self):
        z = schedule(History(4, [(0, 1), (2, 3)]), [], range(4))
        r = freedom(z, 3)
        self.assertEqual((r.count, r.volume, r.menus), (9, 4, 4))
        for scope, rows in r.bags:
            self.assertEqual(sum(c for _, c in rows), 9)

    def test_limit(self):
        z = schedule(History(1, []), [], [0])
        with self.assertRaises(OverflowError):
            freedom(z, 3, limit=4)
        self.assertEqual(freedom(z, 3).volume, 3)
