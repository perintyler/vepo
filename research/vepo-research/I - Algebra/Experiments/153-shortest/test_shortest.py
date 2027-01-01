import unittest

from guards import Plan, Leaf, put
from shortest import shortest


A = Leaf(0o100644, b'x')
B = Leaf(0o100755, b'x')


def target(old, new):
    paths = tuple(bytes([97+i]) for i in range(len(old)))
    def items(states):
        return tuple((p, v) for p, v in zip(paths, states) if v)
    return Plan(paths, items(old), items(new))


class Shortest(unittest.TestCase):
    def test_route(self):
        z = shortest(target([A, B, None], [None, A, B]), A)
        self.assertEqual(len(z.atoms), 2)
        self.assertEqual(z.matching, 2)

    def test_holes(self):
        for x, y, cost in [([A, None], [A, None], 2), ([A, None], [B, None], 3),
                           ([None], [None], 2), ([A, B, None], [B, A, None], 3),
                           ([None, None], [B, None], 2), ([], [], 0)]:
            self.assertEqual(len(shortest(target(x, y), A).atoms), cost)

    def test_mixed(self):
        with self.assertRaises(ValueError):
            shortest(put(b'a', A), A)
