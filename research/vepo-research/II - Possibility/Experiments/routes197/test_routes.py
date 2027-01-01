"""Small explicit distance oracles for principal edits and partial goals."""

from collections import Counter, deque
from random import Random
from unittest import TestCase

from atomic_groups import Groups
from edit_routes import replay, run, shortest
from order_blocks import Work
from products import bits
from reset_cut import distribution, factored


def bfs(groups, source):
    distances = {source: 0}
    queue = deque([source])
    while queue:
        x = queue.popleft()
        for b in groups.pred:
            for y in (x | groups.pred[b] | b, x & ~(groups.succ[b] | b)):
                if y not in distances:
                    distances[y] = distances[x] + 1
                    queue.append(y)
    return distances


class TestRoutes(TestCase):
    def test_unobserved_trigger(self):
        a = Groups(list("abp"), [(-3, 1), (-3, 2)])
        self.assertEqual(shortest(a, 0, 3, 3, Work()), (3,))
        b = Groups(list("xabp"), [(-2, 1), (-3, 1), (-4, 2), (-4, 3)])
        self.assertEqual(shortest(b, 0, 7, 6, Work()), (4,))
        self.assertEqual(len(shortest(b, 0, 7, 15, Work())), 2)

    def test_alternation(self):
        a = Groups(list("abcqefgp"), [(-i, 4) for i in (5, 6, 7)] +
                   [(-8, i) for i in (1, 2, 3, 5, 6, 7)])
        self.assertEqual(shortest(a, 0, 15, 255, Work()), (8, -4, 4))

    def test_small_orders(self):
        rng = Random(197)
        for _ in range(64):
            n = rng.randrange(1, 8)
            groups = Groups(list(range(n)), [(-i, j) for i in range(1, n + 1)
                                             for j in range(1, i) if rng.randrange(4) == 0])
            hist = Counter()
            for x in range(1 << n):
                if any(groups.pred[b] & ~x for b in bits(x)):
                    continue
                dist = bfs(groups, x)
                hist.update(dist.values())
                for mask in (groups.universe, rng.getrandbits(n)):
                    y = rng.choice(list(dist))
                    word = shortest(groups, x, y, mask, Work())
                    optimum = min(d for z, d in dist.items() if not (z ^ y) & mask)
                    self.assertEqual(len(word), optimum)
                    self.assertEqual(replay(groups, x, word) & mask, y & mask)
            self.assertEqual(distribution(groups.pred, Work())[0], hist)
            self.assertEqual(factored(groups.pred, 1 << rng.randrange(n), Work()), hist)

    def test_dual_and_empty(self):
        a = Groups(list("abcde"), [(-5, i) for i in range(1, 5)])
        counts, cut = distribution(a.pred, Work(), threshold=0)
        self.assertEqual(cut, dict(dual=True, hub=5))
        self.assertEqual(sum(counts.values()), 17**2)
        self.assertEqual(counts, distribution(a.pred, Work())[0])
        self.assertEqual(run({}, {}, histogram=True)["whole_state_counts"], {0: 1})
        with self.assertRaises(ValueError):
            shortest(a, 16, 0, 0, Work())
        with self.assertRaises(ValueError):
            shortest(a, 0, 0, 32, Work())
        with self.assertRaises(ValueError):
            replay(a, 0, [0])

    def test_empty_goal(self):
        a = Groups(list("abc"), [])
        self.assertEqual(shortest(a, 0, 7, 0, Work()), ())
