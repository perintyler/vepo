from unittest import TestCase

from jointvotes import choices, minimize, prefixes


class JointVotes(TestCase):
    def test_conflict(self):
        x = prefixes([0, 1, 2, 3])
        y = prefixes([1, 0, 3, 2])
        rows = [choices(c, d, x, y)[0] for c, d in ((2, 2), (8, 8), (1, 5))]
        self.assertEqual(minimize(rows)[0].bit_count(), 5)

    def test_common(self):
        x = prefixes([0, 1, 2])
        y = prefixes([2, 1, 0])
        rows = [choices(c, 7, x, y)[0] for c in (1, 4)]
        self.assertEqual(minimize(rows)[0].bit_count(), 2)

    def test_guard(self):
        self.assertRaises(ValueError, choices, 1, 2, [1], [1])
        self.assertRaises(OverflowError, minimize, [[1]], 0)
