"""Independent finite image and distance oracles for the paired repair solver."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from image_front import ImageFront
from image_policy import ImagePolicy, implies, signal
from order_blocks import Work
from repair_rules import labels, valid


def oracle(x, base, final, callers, chunks):
    models = [dict(zip(x, bits)) for bits in product([False, True], repeat=len(x))]
    obs = {i: q for i, (_, q, _) in enumerate(chunks)}
    start = labels(x, obs)
    results = set()
    for u in models:
        if not valid(u, base) or labels(u, obs) != start:
            continue
        for v in models:
            if not valid(v, final) or labels(v, callers) != labels(u, callers):
                continue
            delta = frozenset(start ^ labels(v, obs))
            price = (len({chunks[j][0] for j in delta}), sum(chunks[j][2] for j in delta),
                     sum(u[i] != v[i] for i in x))
            results.add((price, delta))
    return {(p, d) for p, d in results
            if not any(q != p and all(i <= j for i, j in zip(q, p)) for q, e in results)}


class TestImages(unittest.TestCase):
    def test_hidden_ties(self):
        chunks = [("a", (1, 2), 1), ("a", (1, -2), 1)]
        for v in (True, False):
            front = ImageFront({1: False, 2: v}, set(), {(1,)}, {}, chunks)
            results = front.effects()
            self.assertEqual(set(results), {((1, 1, 1), frozenset([j])) for j in range(2)})
            self.assertEqual({x[2] for x, y in results.values()}, {True, False})

    def test_random(self):
        rng = Random(693)
        terms = list(range(1, 5)) + list(range(-4, 0)) + [TRUE, -TRUE]

        def clause(n):
            return tuple(rng.choice(terms) for _ in range(n))

        for _ in range(240):
            x = {i: bool(rng.randrange(2)) for i in range(1, 5)}
            base = {r for r in (clause(2) for _ in range(6)) if valid(x, [r])}
            final = base | {clause(rng.randrange(1, 4)) for _ in range(4)}
            chunks = [(str(i % 2), clause(2), rng.randrange(1, 6)) for i in range(5)]
            callers = {0: chunks[0][1]} if rng.randrange(2) else {}
            args = x, base, final, callers, chunks
            self.assertEqual(set(ImageFront(*args).effects()), oracle(*args))

    def test_unknown_caller(self):
        with self.assertRaises(ValueError):
            ImageFront({1: True}, set(), set(), {0: (1,)}, [])

    def test_infeasible(self):
        self.assertFalse(ImageFront({1: False}, set(), {()}, {}, []).effects())

    def test_signed_guard(self):
        p = ImagePolicy.__new__(ImagePolicy)
        p.guard = [(signal(0), -signal(2)), (signal(1),)]
        for bits in product([False, True], repeat=3):
            active = {i for i, flag in enumerate(bits) if flag}
            self.assertEqual(p.accepts(active), (bits[0] or not bits[2]) and bits[1])

    def test_corrupt_proof(self):
        implies({(1,), (-1, 2)}, {(2,)}, Work())
        with self.assertRaises(ValueError):
            implies({(1,), (-1, 2)}, {(-2,)}, Work())
