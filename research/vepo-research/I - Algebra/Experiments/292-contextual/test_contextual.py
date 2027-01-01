import unittest

from contextual import distinguish, selectors, sweep
from pooled import profiles, project


class Context(unittest.TestCase):
    def test_late_choice(self):
        left, right, early = selectors(2)
        self.assertEqual(distinguish(left, right, early, 3), (5, 3, True, False))
        a = profiles(left, 3)
        b = profiles(right, 3)
        self.assertEqual(project(a), ((3, 3), (4, 2)))
        self.assertNotEqual(sweep(a, 1), sweep(b, 1))

    def test_identity(self):
        a, _, c = selectors(2)
        self.assertIsNone(distinguish(a, a, c, 2))
