import unittest
from guards import Guard, Leaf, Original, Plan, put
from itinerary import minimum


def instance(required, extra, length=2):
    def leaf(v):
        return Leaf(7, str(v).encode())
    old, new = {}, {}
    for i, (x, y) in enumerate(required):
        names = [f'r{i}-{j}'.encode() for j in range(length)]
        for p, q in zip(names, names[1:]):
            old[p], new[q] = Guard.PRESENT, Original(p)
        old[names[-1]], new[names[0]] = leaf(y), leaf(x)
    for j, (x, y) in enumerate(extra):
        p = f'c{j}'.encode()
        old[p], new[p] = leaf(y), leaf(x)
    return Plan(tuple(sorted(old)), tuple(sorted(old.items())), tuple(sorted(new.items())))


class Itinerary(unittest.TestCase):
    def test_exact_guard(self):
        a = Leaf(7, b'x')
        self.assertEqual(len(minimum(put(b'p', a, a)).atoms), 1)

    def test_capacity(self):
        r = [(0, 1), (2, 1), (2, 3)]
        for capacity, optimum in [(1, 2), (2, 1)]:
            p = instance(r, [(1, 2)]*capacity)
            self.assertEqual(len(minimum(p).atoms), len(p.roots)+optimum)

    def test_chains(self):
        p = instance([(0, 1), (3, 4)], [(1, 2), (2, 3)], length=10)
        self.assertEqual(len(minimum(p).atoms), 23)
