"""Small exhaustive controls for switch repair and universal caller additions."""

from itertools import combinations, product
from random import Random
import unittest

from attached_rules import TRUE
from caller_additions import Additions, largest, restrictions
from order_blocks import Work
from repair_relation import Repairs
from repair_rules import excess_event, labels, valid
from repair_sources import changed
from source_space import seam_guards


def models(n):
    for values in product((False, True), repeat=n):
        yield dict(enumerate(values, 1))


class TestRepairs(unittest.TestCase):
    def test_ties_and_hidden_states(self):
        rows = [(-1, 3), (1, -3)]
        guards = [(-2, 1), (-6, 5)]
        observed = {0: (2, 4)}
        engine = Repairs(range(1, 7), rows, guards, observed)
        event = excess_event(rows, observed, engine.program, Work())
        for x in models(6):
            if not valid(x, rows):
                continue
            options = {frozenset(i for i in y if x[i] != y[i]) for y in models(6)
                       if valid(y, rows+guards) and labels(x, observed) == labels(y, observed)}
            best = min(map(len, options))
            self.assertEqual(set(engine.nearest(x)), {s for s in options if len(s) == best})
            fallback = engine.fallback(x)
            self.assertEqual(valid(x, event), best < sum(x[i] != fallback[i] for i in x))
        self.assertEqual(engine.work["parts"], 4)

    def test_bad_query(self):
        engine = Repairs({1}, [(1,)], [], {})
        for x in ({}, {1: False}, {1: 1}, {1: True, 2: False}):
            with self.assertRaises(ValueError):
                engine.nearest(x)

    def test_conflicting_updates(self):
        with self.assertRaises(OverflowError):
            Repairs({1, 2}, [], [(1, 2), (-1,)], {})

    def test_immutable_caller(self):
        with self.assertRaises(OverflowError):
            Repairs({1}, [], [(1,)], {2: (1, TRUE)})

    def test_seams(self):
        chunks = [("a", 0, 3, -1), ("a", 1, 3, 2)]
        rule = seam_guards(chunks, [b"fn f() {}\n", b"//! doc\n"], [2, 1], Work())
        self.assertEqual(rule, [(-3, -2, 1)])
        with self.assertRaises(ValueError):
            seam_guards(chunks, [b"// no LF", b"//! doc\n"], [0, 1], Work())
        with self.assertRaises(ValueError):
            seam_guards(chunks, [b"x\n", b"\n"], [-1, 0], Work())
        self.assertEqual(changed({"a": b"x", "b": b"x"}, {"a": b"y"}), ["a", "b"])

    def test_no_uniform_extension(self):
        w = Work()
        weights = {i: 1 for i in [1, 2, 4, 8]}
        z, edges = restrictions(weights, [3, 9, 6, 12], [3, 4, 8], w)
        self.assertEqual(largest(weights, z, edges, w)[0], 0)
        z, edges = restrictions(weights, [12], [4, 8], w)
        self.assertEqual(largest(weights, z, edges, w)[:2], (1, 2))

    def test_grouped_bundles(self):
        rng = Random(645)
        xs = list(models(5))

        def lit():
            return rng.choice([-1, 1])*rng.randint(1, 5)

        trials = 0
        for _ in range(128):
            rows = [tuple({lit(), lit()}) for _ in range(4)]
            extra = [(lit(),), (lit(),)]
            obs = {j: (lit(), lit()) for j in range(5)}
            obs[5] = obs[0]
            old = {frozenset(labels(x, obs)) for x in xs if valid(x, rows)}
            event = {frozenset(labels(x, obs)) for x in xs if valid(x, rows+extra)}
            if not event:
                continue
            trials += 1
            solver = Additions(xs[0].keys(), rows, extra, obs)
            missing = obs.keys() - set().union(*event)
            allowed = [set(u) for k in range(len(missing)+1) for u in combinations(missing, k)
                       if all(any(s | set(u) <= t for t in old) for s in event)]
            best = max(map(len, allowed))
            self.assertEqual(solver.unavailable, missing)
            self.assertIn(solver.bundle, allowed)
            self.assertEqual(len(solver.bundle), best)
            self.assertEqual(solver.ties, sum(len(u) == best for u in allowed))
            x, y = solver.example()
            self.assertLessEqual(labels(x, obs) | solver.bundle, labels(y, obs))
        self.assertGreater(trials, 32)


if __name__ == "__main__":
    unittest.main()
