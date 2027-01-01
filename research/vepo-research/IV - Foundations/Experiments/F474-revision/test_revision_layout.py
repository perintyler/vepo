from itertools import product
from random import Random
import unittest

from revision_layout import RevisionLayout


class RevisionLayoutTests(unittest.TestCase):
    def replay(self, view, state):
        counts = tuple(sum(state[x] for x in row) for row in view.groups)
        plan = view.plan(counts)
        self.assertTrue(set(plan.pairs) <= set(view.pairs))
        parities = tuple(state[i] ^ state[j] for i, j in plan.pairs)
        sites = plan.sites(parities)
        self.assertEqual(len(set(sites)), len(sites))
        self.assertEqual(plan.decode(parities, tuple(state[x] for x in sites)), state)
        return len(parities) + len(sites)

    def test_every_small_state(self):
        layout = RevisionLayout()
        for n in (3, 4):
            view = layout.snapshot()
            for state in product((0, 1), repeat=3*n):
                self.replay(view, state)
            layout.append()

    def test_growth(self):
        layout = RevisionLayout()
        rng = Random(474)
        for n in range(3, 81):
            old = layout.snapshot()
            before = (old.groups, old.pairs)
            h = layout.append()
            view = layout.snapshot()
            self.assertEqual(before, (old.groups, old.pairs))
            self.assertEqual(sorted(sum(view.groups, ())), list(range(3*(n+1))))
            self.assertTrue(all(len({x//3 for x in row}) == 3 for row in view.groups))
            self.assertTrue(all(x//3 != y//3 for x, y in view.pairs))
            self.assertEqual(len(set(sum(view.pairs, ()))), 2*len(view.pairs))
            self.assertGreaterEqual(h, n-8)
            moves = sum(len(set(a)-set(b)) for a, b in zip(old.groups, view.groups))
            changes = len(set(old.pairs) ^ set(view.pairs))
            self.assertEqual((moves, changes), {
                3: (2, 3), 4: (3, 10), 5: (3, 10), 7: (4, 15), 8: (5, 15)
            }[n-h])
            for i, row in enumerate(old.groups):
                if min(row) < 3*h:
                    self.assertEqual(view.groups[i], row)
            self.assertEqual({p for p in view.pairs if p[0] < 3*h},
                             {p for p in old.pairs if p[0] < 3*h})
            self.replay(old, tuple(rng.randrange(2) for _ in range(3*n)))

    def test_logical_peer_order(self):
        layout = RevisionLayout()
        layout.append()
        layout.append()
        view = layout.snapshot()
        a, b, c, d = view.blocks[0]
        self.assertEqual((a, b, c, d), (0, 4, 3, 1))
        plan = view.plan((1, 3, 0, 2, 1))
        x, y, z = (view.groups[i] for i in (a, b, c))
        expected = ((x[0], y[0]), (y[1], z[1]), (x[1], z[0]))
        self.assertEqual(plan.pairs, tuple(tuple(sorted(p)) for p in expected))

    def test_all_windows(self):
        layout = RevisionLayout()
        for n in range(3, 19):
            view = layout.snapshot()
            reads = 0
            for start in range(n+1):
                state = [0]*(3*n)
                for end in range(start, n+1):
                    if end < n:
                        state[3*end:3*end+3] = (1, 1, 1)
                    else:
                        state[-3:-1] = (1, 1)
                    reads += self.replay(view, tuple(state))
            self.assertEqual(reads, (5*n*(2*n+1)//3+4, (10*n*n+16*n-8)//3,
                                     (10*n*n+21*n-22)//3+4)[n % 3])
            layout.append()

    def test_invalid_reports(self):
        view = RevisionLayout().snapshot()
        for bad in ((1, 2), (0, True, 0), (4, 1, 0), [0, 0, 0]):
            with self.assertRaises(ValueError):
                view.plan(bad)
        plan = view.plan((1, 1, 1))
        for bad in ((), (1, 2, 0), [1, 0, 1]):
            with self.assertRaises(ValueError):
                plan.sites(bad)
        for bad in ((1,), (1, 0, 0), (1, True), (0, 0)):
            with self.assertRaises(ValueError):
                plan.decode((1, 1, 1), bad)
