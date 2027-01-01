"""Oracle and failure controls for grounded caller optimization."""

from itertools import product
from random import Random
import unittest

from attached_rules import TRUE
from call_paths import clauses, covered, graph, provenance, supported, verify_paths
from conditioned_search import Bounds, search
from order_blocks import Work
from residual_search import Infeasible
from rust_observations import check_positions
from switch_reduction import reduced_maximum
from weighted_buckets import Diagram, IMPOSSIBLE, ZERO


class PathTests(unittest.TestCase):
    def test_alias_glob_and_wrong_arity(self):
        files = {("crate1",): "a", ("crate1", "inner"): "b",
                 ("crate1", "inner", "tests"): "c"}
        # b imports crate::f as g, then c imports super::*.
        records = [[("A", 0, 1, 2, ("f",))],
                   [("R", 0, 1, 2, ("crate", "f", "g")), ("A", 0, 1, 1, ("g",))],
                   [("G", 0, 1, 2, ("super", "*"))],
                   [("C", 0, 1, 2, ("g",))]]
        paths = ["a", "b", "c", "c"]
        seeds, edges, requests = graph(paths, records, files)
        w = Work()
        data = provenance(seeds, edges, w)
        laws = supported(data, requests, [[True]*4], w)
        key = (3, "c", "g", ("call", 2))
        self.assertEqual(laws[key], [(0, 1, 2)])
        chunks = [(p, j, TRUE, j+1) for j, p in enumerate(paths)]
        rows = clauses(chunks, laws, w)
        for mask in product((False, True), repeat=4):
            self.assertEqual(all(any(mask[abs(t)-1] == (t > 0) for t in row) for row in rows),
                             not mask[3] or all(mask[:3]))

    def test_no_circular_support(self):
        links = [(0, "a", "f", "b", "f"), (1, "b", "f", "a", "f")]
        w = Work()
        self.assertFalse(provenance([], links, w))
        request = (2, "a", "f", ("call", 2))
        with self.assertRaises(ValueError):
            verify_paths([], links, [request], ["a", "b", "c"],
                         {("c", *request[1:])}, w)

    def test_update_and_ordinary_initializer(self):
        w = Work()
        seeds = [(0, "a", "T", ("struct", ("x", "y")))]
        data = provenance(seeds, [], w)
        update = (1, "a", "T", ("U", ("x",)))
        ordinary = (1, "a", "T", ("E", ("x",)))
        laws = supported(data, [update, ordinary], [[True, True]], w)
        self.assertEqual(set(laws), {update})
        self.assertFalse(covered(laws[update], [False, True]))

    def test_occurrence_seam(self):
        row = ("D", 3, 4, 1, ("f",))
        chunks = [("a", i, TRUE, TRUE, 9) for i in range(2)]
        shifted = ("D", 12, 13, 1, ("f",))
        check_positions([[0, 1]], chunks, [[row], [row]], [[row, shifted]])
        for found in [[row], [row, row]]:
            with self.assertRaises(ValueError):
                check_positions([[0, 1]], chunks, [[row], [row]], [found])


class SolverTests(unittest.TestCase):
    def test_negative_interaction_and_opposite_directions(self):
        v, _ = reduced_maximum({1, 2}, [(-1, 2)], [(1, TRUE), (2, TRUE), (1, 2)],
                               [1, 1, -2], Work())
        self.assertEqual(v, 1)
        v, _ = reduced_maximum({1, 2, 3}, [(-1, 2), (1, 3)], [(2, TRUE), (3, TRUE)],
                               [1, 1], Work())
        self.assertEqual(v, 2)

    def test_propagation_chain(self):
        d = Diagram(3, Work())
        force = d.make(1, IMPOSSIBLE, ZERO)
        middle = d.make(2, IMPOSSIBLE, ZERO)
        last = d.make(3, IMPOSSIBLE, ZERO)
        first_rule = d.make(1, ZERO, middle)
        second_rule = d.make(2, ZERO, last)
        prize = d.make(3, (1, 7), (1, -1))
        edges = [prize, second_rule, first_rule, force]
        bounds = Bounds(d.nodes, 1, d.work)
        self.assertEqual(bounds.loss([t for t, _ in edges]), 8)
        self.assertEqual(search(d.nodes, edges, [1, 2, 3], 1, Work()),
                         (-1, {1: True, 2: True, 3: True}))

    def test_signed_optimization(self):
        rng = Random(627)
        for j in range(180):
            n = 1+j % 8
            variables = list(range(1, n+1))
            literals = variables + [-i for i in variables] + [TRUE, -TRUE]
            rows = [tuple(rng.choices(literals, k=rng.randint(1, 4)))
                    for _ in range(rng.randrange(16))]
            terms = [tuple(rng.choices(literals, k=2)) for _ in range(12)]
            weights = [rng.randint(-8, 8) for _ in terms]
            values = {}
            for bits in product((False, True), repeat=n):
                def holds(t):
                    return (abs(t) == TRUE or bits[abs(t)-1]) == (t > 0)

                if all(any(map(holds, row)) for row in rows):
                    values[bits] = sum(w for t, w in zip(terms, weights) if all(map(holds, t)))
            inputs = variables, rows, terms, weights, Work()
            if not values:
                with self.assertRaises(Infeasible):
                    reduced_maximum(*inputs, extra=j % 3)
                continue
            score, model = reduced_maximum(*inputs, extra=j % 3)
            self.assertEqual(score, max(values.values()))
            self.assertEqual(score, values[tuple(model[i] for i in variables)])


if __name__ == "__main__":
    unittest.main()
