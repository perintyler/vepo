import unittest

from contextual import selectors
from expose import expose, separate, probe_three
from pooled import profiles


class Exposure(unittest.TestCase):
    def test_witness(self):
        x, y, _ = selectors(2)
        a, b = profiles(x, 3), profiles(y, 3)
        direction, v, t = separate(a, b)
        self.assertTrue(direction)
        self.assertEqual(tuple(t.worst-z for z in t.charges()), v[:-2])
        self.assertTrue(probe_three(a, (v[0], v[1], v[2])))
        self.assertFalse(probe_three(b, (v[0], v[1], v[2])))
        self.assertIsNone(separate(a, a))

    def test_gates(self):
        t = expose((2, 5, 3, 2, 2))
        for g in t.gates:
            self.assertTrue(g.allowed(lambda p: 0))
            self.assertFalse(g.allowed(lambda p: p == ('pad', 0)))
            self.assertTrue(g.allowed(lambda p: p in [('pad', 0), ('key', 0)]))
        self.assertEqual(expose((0, 0)).worst, 0)
        with self.assertRaises(ValueError):
            expose((2, 3, 1))
