"""Small independent oracles for the screened median index."""

from itertools import product
from random import Random
from types import SimpleNamespace
import unittest

from attached_inverse import satisfies
from order_blocks import Work
from overlap_cover import certify, hit, refine
from rust_screen import collisions, derive, endpoint, expand


class ScreenTests(unittest.TestCase):
    def test_use(self):
        raw = b"pub(crate) use crate::m::{self as A,X as Y,n::{Z, W,}};"
        self.assertEqual(expand(raw), [("crate", "m"), ("crate", "m", "X"),
                                       ("crate", "m", "n", "Z"), ("crate", "m", "n", "W")])
        for raw in [b"use p::*;", b"use ::a::b;", b"use a /*x*/ ::foo;", b"use foo::{x y};"]:
            with self.assertRaises(ValueError):
                expand(raw)
        files = {("vepo_a",): "lib", ("vepo_b",): "other", ("vepo_a", "x"): "x"}
        for buf, pair in [(b"use super::A;", ("lib", "A")), (b"use self::A;", ("x", "A")),
                          (b"use vepo_b::Thing as T;", ("other", "Thing")),
                          (b"use crate::x::r#type;", ("x", "type")), (b"use other::Z;", None)]:
            self.assertEqual(endpoint(expand(buf)[0], ("vepo_a", "x"), files), pair)

    def test_implications(self):
        atlas = SimpleNamespace(paths=["p", "q"], streams=[[(1, b"")], [(-2, b""), (3, b"")]])
        a = SimpleNamespace(atlas=atlas)
        chunks = [("p", 0, 4, 1, 1, 1), ("q", 0, 5, -2, 1, 1), ("q", 1, 5, 3, 1, 1)]
        names = [("value", "f", "function_item", 0, 1)]
        inventory = [([], [b"use crate::q::{f as g,missing};"]), (names, []), (names, [])]
        files = {("vepo_a",): "p", ("vepo_a", "q"): "q"}
        work = Work()
        rows, requests = derive(a, chunks, inventory, files, work)
        self.assertEqual(len(requests), 1)
        self.assertEqual(work["no_support"], 1)
        collision, = collisions(a, chunks, [[], names, names], work)
        for bits in product([False, True], repeat=5):
            x = dict(enumerate(bits, 1))
            self.assertEqual(all(satisfies(c, x) for c in rows),
                             not (x[1] and x[4]) or (x[5] and (not x[2] or x[3])))
            self.assertEqual(satisfies(collision[-1], x), not (x[5] and not x[2] and x[3]))


class CoverTests(unittest.TestCase):
    def test_tie(self):
        with self.assertRaisesRegex(ValueError, "multiple minimum"):
            certify({1}, [], [[(1,)], [(-1,)]], [1, 1], Work())

    def test_hidden_contradiction(self):
        # Propagation alone fails to refute the four forbidden assignments.
        clauses = [(i, j) for i in (-1, 1) for j in (-2, 2)]
        with self.assertRaisesRegex(ValueError, "unattained"):
            certify({1, 2}, clauses, [], [], Work())

    def test_small_oracle(self):
        rng = Random(549)
        for _ in range(500):
            n = rng.randint(1, 9)
            cores = [rng.sample(range(n), rng.randint(1, n)) for _ in range(rng.randint(0, 15))]
            weights = [rng.randint(1, 5) for _ in range(n)]
            value, ways, paid = hit(cores, weights, Work())
            costs = [sum(a*b for a, b in zip(weights, bits)) for bits in product([0, 1], repeat=n)
                     if all(any(bits[j] for j in c) for c in cores)]
            self.assertEqual((value, ways), (min(costs), costs.count(min(costs))))
            self.assertTrue(all(set(paid).intersection(c) for c in cores))
            self.assertEqual(sum(weights[i] for i in paid), value)
            hard = [tuple(-1-j for j in c) for c in cores]
            prefs = [[(j+1,)] for j in range(n)]
            _, bound, count, _ = refine(hard, prefs, weights, Work())
            self.assertEqual(bound, value)
            self.assertGreaterEqual(count, ways)
            if count == 1:
                result = certify(set(range(1, n+1)), hard, prefs, weights, Work())
                self.assertEqual(result[-1][0], ways)


if __name__ == "__main__":
    unittest.main()
