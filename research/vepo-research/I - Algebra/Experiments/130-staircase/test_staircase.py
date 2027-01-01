from itertools import product
import unittest

from staircase import evaluate, polynomial, staircase


def solve(sizes, factors):
    p = polynomial(sizes, factors)
    costs = {x: evaluate(p, x) for x in product(*(range(n) for n in sizes))}
    opt = min(costs.values())
    winners = [x for x, c in costs.items() if c == opt]
    return staircase(sizes, p, lambda q: max(winners, key=lambda x: evaluate(q, x)))


class StaircaseTests(unittest.TestCase):
    def test_parity(self):
        factors = [((0, 1, 2), lambda x: sum(x) % 2)]
        z = solve([2]*4, factors)
        self.assertEqual(z.blocks, ((0, 1, 2), (3,)))
        # The four parity rows on (1,x,y,z) are independent. Multiplying
        # them by the free fourth bit supplies another four dimensions.
        self.assertEqual(z.rank, 8)

    def test_quartic_cancellation(self):
        factors = [((0, 1, 2), lambda x: 2*(sum(x) % 2)),
                   ((0, 1, 2, 3), lambda x: -(sum(x[:3]) % 2)*x[3])]
        z = solve([2]*4, factors)
        self.assertEqual(z.blocks, ((0, 1, 2), (3,)))
        self.assertEqual(z.reduced, {})

    def test_missing_corner(self):
        z = solve([2]*3, [((0, 1, 2), lambda x: int(all(x)))])
        self.assertEqual(z.rules, {})
        self.assertEqual(z.blocks, ((0, 1, 2),))

    def test_categories(self):
        z = solve([3]*3, [((0, 1, 2), lambda x: (x[0]-x[1])**2*(1+x[2]))])
        self.assertEqual(z.blocks, ((0, 1), (2,)))
        self.assertEqual(solve([], []).blocks, ())
