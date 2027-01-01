import unittest
from guards import Guard, Original, Plan
from tiers import optimize


def instance(r, arcs):
    roots = tuple(f'r{i:03}'.encode() for i in range(r))
    s, t = [], []
    for j, (u, v) in enumerate(arcs):
        p = roots[u]+f'/in/{j}'.encode()
        q = roots[v]+f'/out/{j}'.encode()
        s.append((p, Guard.PRESENT))
        t.append((q, Original(p)))
    return Plan(roots, tuple(sorted(s)), tuple(sorted(t)))


class Tiers(unittest.TestCase):
    def test_triangle(self):
        z = instance(3, [(i, j) for i in range(3) for j in range(3) if i != j])
        self.assertEqual(optimize(z, 9).cost, 12)
        self.assertEqual(optimize(z, 10).cost, 10)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            optimize(instance(2, [(0, 1), (1, 0)]), 7)
        with self.assertRaises(ValueError):
            optimize(instance(2, [(0, 1), (1, 0)]*2), 6)
