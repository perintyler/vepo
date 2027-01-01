"""Explicit finite oracles for navigation and compressed state updates."""

from random import Random
from unittest import TestCase

from atomic_groups import Groups
from future_queries import Queries, active
from ideal_index import Ideals
from order_blocks import Work
from products import bits
from state_navigator import Cache, Navigator, Session


def states(a):
    return [x for x in range(a.universe + 1) if all(a.pred[b] & ~x == 0 for b in bits(x))]


def walk(q, x, batch):
    """Use ordinary graph closure and retain reached local version choices."""
    pending = [b.bit_length() - 1 for b in bits(batch)]
    seen = set()
    while pending:
        j = pending.pop()
        if j not in seen:
            seen.add(j)
            pending.extend(i for i, t in q.arcs[j] if active(t, x))
    return tuple((i, x & q.masks[i]) for i in sorted(seen))


class TestNavigator(TestCase):
    def test_induced_order(self):
        a = Groups(list("abcde"), [(-2, 1), (-3, 2), (-5, 4)])
        index = Ideals(a, Work())
        for mask in range(32):
            ordered = sorted({x & mask for x in states(a)},
                             key=lambda m: tuple(bool(b & m) for b in bits(mask)))
            self.assertEqual(index.size(mask), len(ordered))
            for i, x in enumerate(ordered):
                self.assertEqual(index.rank(mask, x), i)
                self.assertEqual(index.select(mask, i), x)
        with self.assertRaises(ValueError):
            index.rank(5, 4)
        with self.assertRaises(ValueError):
            index.select(5, 3)

    def test_outside_import(self):
        # r requires p. q enables a lookup of p. h never matters.
        a = Groups(list("pqrh"), [(-3, 1)])
        q = Queries(a, {"root": 1}, [[(1, 2)], []], [2, 1])
        nav = Navigator(q)
        self.assertEqual(nav.shared, 1)
        for shared in (False, True):
            s = Session(nav, 1, shared)
            for initial in states(a):
                x = initial
                cache = s.capture(x)
                self.assertEqual(cache, s.capture(initial ^ 8))
                for action in (3, -3, 2, -1, -2):
                    cache = s.advance(cache, action)
                    x = nav.edit(x, action)
                    self.assertEqual(cache, s.capture(x))
            self.assertEqual(s.advance(s.capture(0), 3), s.capture(1))
            self.assertNotEqual(s.capture(0), s.capture(1))
        for bad in (Cache(2, 0, 2), Cache(0, 0, 0), Cache(2, 1, 0)):
            with self.assertRaises(ValueError):
                Session(nav, 1).extend(bad)

    def test_strict_bound_gap(self):
        # A calls leaf while absent, B calls leaf when present, B requires A.
        a = Groups(list("abp"), [(-2, 1)])
        q = Queries(a, {"root": 1}, [[(1, -1), (1, 2)], []], [3, 4])
        nav = Navigator(q)
        self.assertEqual(nav.summary()["worst_range"], [1, 2])
        s = Session(nav, 1)
        self.assertEqual(s.alphabet(s.capture(1)), 2)
        self.assertEqual(s.alphabet(s.capture(0)), 1)

    def test_empty_and_limits(self):
        a = Groups([], [])
        nav = Navigator(Queries(a, {}, [], []))
        self.assertEqual(nav.summary()["worst_range"], [1, 1])
        self.assertEqual(Session(nav, 0).capture(0), Cache(0, 0, 0))
        with self.assertRaises(ValueError):
            nav.edit(0, 1)
        with self.assertRaises(OverflowError):
            Ideals(Groups(["a"], []), Work(ideals=1_000_000)).size(1)

    def test_exhaustive(self):
        rng = Random(19202)
        for _ in range(128):
            n = rng.randint(1, 6)
            a = Groups(list(range(n)), [(-i, j) for i in range(1, n+1)
                                        for j in range(1, i) if rng.random() < 0.2])
            xs = states(a)
            size = rng.randint(1, 4)
            arcs = [[(j, rng.randint(-n, n)) for j in range(size)
                     if rng.random() < 0.32] for _ in range(size)]
            masks = [rng.randrange(1 << n) for _ in arcs]
            for i, out in enumerate(arcs):
                for _, t in out:
                    if t:
                        masks[i] |= 1 << (abs(t)-1)
            q = Queries(a, {str(j): 1 << j for j in range(size)}, arcs, masks)
            nav = Navigator(q)
            for b in a.pred:
                edges = [x for x in xs if x & b and not x & a.succ[b]]
                for j in bits(q.catalog):
                    values = [walk(q, x, j) != walk(q, x ^ b, j) for x in edges]
                    self.assertEqual(bool(q.visible[b] & j), any(values))
                    self.assertEqual(bool(q.always[b] & j), all(values))
            bounds = nav.summary()
            worst = 0
            for batch in range(q.catalog+1):
                session = Session(nav, batch)
                keys = {}
                for x in xs:
                    answer = walk(q, x, batch)
                    keys.setdefault(answer, set()).add(x & session.essential)
                for x in xs:
                    cache = session.capture(x)
                    self.assertEqual(session.alphabet(cache), len(keys[walk(q, x, batch)]))
                    b = rng.randrange(1, n+1) * rng.choice([-1, 1])
                    self.assertEqual(session.advance(cache, b), session.capture(nav.edit(x, b)))
                worst = max(worst, max(map(len, keys.values())))
            lo, hi = bounds["worst_range"]
            self.assertLessEqual(lo, worst)
            self.assertLessEqual(worst, hi)
