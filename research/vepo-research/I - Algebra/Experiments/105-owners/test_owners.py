import unittest

from owners import Owners, matching_counts


class OwnerTests(unittest.TestCase):
    def test_contacts(self):
        a = Owners([0]*4, [(i,) for i in range(4)], [1, 2, 2, 0],
                   [None, None, None, False])
        self.assertEqual(a.plan('earliest'), (0, 1))
        for method in ('slots', 'subsets', 'auto'):
            self.assertEqual(a.plan(method), (1, 2))
        self.assertEqual(matching_counts(*a.problem()), [0, 2, 4])
        self.assertEqual(a.parallel(lambda q: [True]*len(q)), 0)
        self.assertFalse(a.plan())
        a.announce([3])
        self.assertEqual(a.needed(), 2)
        self.assertIsNone(a.parallel(lambda q: [True]*len(q)))

    def test_due(self):
        g = Owners([0, 1, 1, 1], [(i,) for i in range(4)], [1, 2, 2, 0],
                   [None, None, None, False])
        self.assertEqual(g.problem()[1], [0, 1])
        self.assertEqual(g.plan(), (0, 1))
        self.assertEqual(matching_counts(*g.problem()), [0, 0, 2])

    def test_guards(self):
        a = Owners([0, 1], [(0, 1)], [5, 6])
        with self.assertRaises(ValueError):
            a.announce([0])
        with self.assertRaises(ValueError):
            a.parallel(lambda q: [True])
        self.assertEqual(a.needed(), 2)

    def test_empty(self):
        a = Owners([], [], [])
        self.assertIsNone(a.parallel(None))
        self.assertEqual(matching_counts(*a.problem()), [1])
