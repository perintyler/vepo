from functools import partial
from random import Random
import unittest

from localplan import network
from watch import Watch


class Watched(unittest.TestCase):
    def actors(self, d, owners):
        return network(d, owners, range(len(d)), factory=partial(Watch, rng=Random(230)))

    def test_channel_is_not_one_event(self):
        a, b = self.actors([1, 2, 5, 10], "AABB").values()
        ch = ("A", "B")
        m = a.complete(0)[ch]
        b.receive(ch, m)
        self.assertEqual(b.enabled, {2})
        b.receive(ch, a.complete(1)[ch])
        b.receive(ch, m)
        self.assertEqual(b.enabled, {2, 3})
        self.assertEqual(b.wakes, 2)

    def test_observed_watch(self):
        a, = self.actors([1, 2, 4, 8, 31], "AAAAA").values()
        for i in range(4):
            j, = [j for j, mask in a.watching.items() if mask]
            a.complete(j)
        self.assertEqual(a.wakes, 4)
        self.assertEqual(a.enabled, {4})
        a.complete(4)
        with self.assertRaises(ValueError):
            a.complete(4)

    def test_empty(self):
        self.assertEqual(self.actors([], ""), {})
