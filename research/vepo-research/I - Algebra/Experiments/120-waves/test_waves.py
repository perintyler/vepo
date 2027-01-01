"""Partial orders and bounded parallel visibility changes."""

import unittest
from undo import History
from waves import schedule


class WaveTests(unittest.TestCase):
    def test_chain(self):
        z = schedule(History(3, [(0, 1), (1, 2), (0, 2)]), range(3), [])
        self.assertEqual(z.layers, ((0,), (1,), (2,)))
        self.assertEqual(set(z.covers()), {(0, 1), (1, 2)})
        self.assertEqual(z.minimum, 0)
        self.assertEqual(z.worst(z.bounded(2)), 2)
        self.assertEqual(z.worst(z.bounded(1)), 6)

    def test_weights(self):
        z = schedule(History(3, [(0, 1)] * 5 + [(1, 2)]), [], range(3))
        self.assertEqual(z.order, (2, 1, 0))
        self.assertEqual(z.worst(z.bounded(2)), 2)
        with self.assertRaises(OverflowError):
            z.bounded(2, width_limit=0)

    def test_opposite(self):
        z = schedule(History(2, [(0, 1)]), [0], [1])
        self.assertEqual(z.minimum, 1)
        self.assertEqual(z.worst(z.layers), 1)
        self.assertEqual(len(z.layers), 1)

    def test_empty(self):
        z = schedule(History(2, [(0, None)]), [1], [1])
        self.assertEqual(z.bounded(1), ())
        with self.assertRaises(ValueError):
            z.worst([[0]])
