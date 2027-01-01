from random import Random
import unittest

from guards import Histories, any_edge, draws_per_candidate, select


class GuardTests(unittest.TestCase):
    def test_transfer(self):
        edges = [(0, 1), (1, 2), (2, 3)]
        def count(*indexes):
            return Histories("aaaa", "aaa", [edges[i] for i in indexes]).count
        self.assertEqual([count(), count(0), count(1), count(2)], [4, 2, 2, 2])
        self.assertEqual((count(0, 1), count(0, 2)), (1, 0))
        self.assertEqual(any_edge("aaaa", "aaa", edges[::2]), 4)
        self.assertEqual(any_edge("aaaa", "aaa", edges[:2]), 3)

    def test_unrank(self):
        h = Histories("ababa", "aba", [(0, 1)])
        self.assertEqual({h.unrank(i) for i in range(h.count)}, {(0, 1, 2), (0, 1, 4)})
        self.assertEqual(Histories("ababa", "aba", [(0, 3), (1, 4)]).count, 0)
        self.assertEqual(Histories("aa", "").unrank(0), ())
        with self.assertRaises(ValueError):
            h.unrank(h.count)
        with self.assertRaises(ValueError):
            Histories("ab", "ab", [(0, 2)])

    def test_selection(self):
        p = select("aaaa", "aaa", [[(0, 1)], [(2, 3)], [(0, 1)]], 2, 4, Random(9))
        self.assertEqual((p.choices, p.support, p.estimated_hits), ((0, 1), (2, 2, 2), 4))
        self.assertGreater(draws_per_candidate(3, 2, 10, 5), 0)
        self.assertEqual(select("ab", "a", [[(0, 1)]], 1, 1, Random(2)).choices, ())
        with self.assertRaises(ValueError):
            select("ab", "ba", [[]], 1, 1, Random(2))
