from collections import Counter
from itertools import combinations, permutations, product
from math import gcd
import unittest

from orbit_plan import distinguish, minimize


def closure(n, generators):
    queue = [tuple(range(n))]
    group = set(queue)
    for a in queue:
        for b in generators:
            c = tuple(a[i] for i in b)
            if c not in group:
                queue.append(c)
                group.add(c)
    return frozenset(group)


def all_groups(n):
    perms = list(permutations(range(n)))
    trivial = closure(n, [])
    basis = {trivial: ()}
    queue = [trivial]
    for group in queue:
        for p in perms:
            if p not in group:
                gens = basis[group] + (p,)
                larger = closure(n, gens)
                if larger not in basis:
                    basis[larger] = gens
                    queue.append(larger)
    return basis


def profile(n, q, k, group):
    support = []
    distributions = []
    for word in product(range(q), repeat=n):
        for chosen in combinations(range(n), k):
            counts = Counter(tuple(word[g[i]] for i in chosen) for g in group)
            scale = gcd(*counts.values())
            support.append(tuple(sorted(counts)))
            distributions.append(tuple(sorted((y, c//scale) for y,c in counts.items())))
    return support, distributions


class OrbitTests(unittest.TestCase):
    def test_exhaustive(self):
        count = observations = 0
        for n, size in ((1, 1), (2, 2), (3, 6), (4, 30)):
            bases = all_groups(n)
            self.assertEqual(len(bases), size)
            for q, k in product((2, 3), range(1, n+1)):
                data = {g: profile(n, q, k, g) for g in bases}
                observations += sum(len(g)*len(data[g][0]) for g in bases)
                for a, b in combinations(bases, 2):
                    count += 1
                    equal = data[a][0] == data[b][0]
                    self.assertEqual(equal, data[a][1] == data[b][1])
                    diff = distinguish(n, q, k, bases[a], bases[b])
                    self.assertEqual(equal, diff is None)
                    if diff is not None:
                        x, pos, y, side = diff
                        self.assertLessEqual(len(pos), k)
                        for j, group in enumerate((a, b)):
                            found = any(tuple(x[p[i]] for i in pos) == y for p in group)
                            self.assertEqual(found, j == side)
        print("Group pairs across settings", count, "tuple evaluations", observations)

    def test_threshold(self):
        cycle, swap = (1, 2, 0), (1, 0, 2)
        left, right = [cycle], [cycle, swap]
        self.assertIsNone(distinguish(3, 2, 3, left, right))
        self.assertIsNotNone(distinguish(3, 3, 2, left, right))
        self.assertEqual(minimize(3, 2, 3, right), (0,))
        self.assertEqual(set(minimize(3, 3, 2, right)), {0, 1})
        self.assertEqual(minimize(3, 3, 0, right), ())
        with self.assertRaises(ValueError):
            distinguish(3, 2, 2, [(0, 0, 2)], [])

    def test_pruning(self):
        generators = list(permutations(range(4)))
        for q, k in ((2, 2), (3, 3), (5, 4)):
            chosen = minimize(4, q, k, generators)
            kept = [generators[i] for i in chosen]
            self.assertIsNone(distinguish(4, q, k, generators, kept))
            for i in range(len(kept)):
                self.assertIsNotNone(distinguish(4, q, k, generators, kept[:i]+kept[i+1:]))


if __name__ == '__main__':
    unittest.main()
