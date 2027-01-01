import unittest

from localplan import design, network


class Dispatch(unittest.TestCase):
    def test_cycle(self):
        # Two local edges forming a cycle with two remote prerequisites.
        with self.assertRaises(ValueError):
            network([1, 2, 5, 10], "ABBA", range(4), [(2, 1), (3, 0)])
        with self.assertRaises(ValueError):
            network([1, 2], "AB", range(2), [(1, 0)])

    def test_overtake(self):
        a, b = network([1, 2, 5, 10], "AABB", range(4)).values()
        x = a.complete(0)
        y = a.complete(1)
        self.assertFalse(b.ready(2))
        with self.assertRaises(ValueError):
            b.complete(2)
        for m in (y, x, x):
            b.receive(("A", "B"), m["A", "B"])
        b.complete(2)
        b.complete(3)
        with self.assertRaises(ValueError):
            b.receive(("A", "B"), 1)

    def test_local(self):
        d = [1, 2, 5, 10]
        a, b = network(d, "AABB", range(4), [(0, 1)]).values()
        self.assertTrue(a.approved(1))
        self.assertFalse(a.ready(1))
        self.assertEqual(design(d, "AABB", range(4)), (2, ()))
