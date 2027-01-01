from collections import Counter
from itertools import product
from unittest import TestCase

from compiler import compile_history
from git_replay import fold, Index
from guards import compose, Plan


class CompilerTests(TestCase):
    def test_spin(self):
        h = compile_history(2, 3, [(0, 1, -7), (1, 1, 2)], 20)
        for x, y in product(range(2), repeat=2):
            self.assertEqual(h.price(h.encode((x, y))), h.offset+4*(3-7*x*y+2*y))

    def test_same_counts(self):
        signatures = []
        for bit in (0, 1):
            h = compile_history(1, bit, [(0, 0, 1-2*bit)], 3)
            signatures.append((h.offset, [(i, j) for i, j, w in h.arcs],
                               [sum(w for i, j, w in h.arcs if i == k)
                                for k in range(h.pins[-1]+1)],
                               [sum(w for i, j, w in h.arcs if j == k)
                                for k in range(h.pins[-1]+1)]))
        self.assertEqual(*signatures)

    def test_guards(self):
        h = compile_history(0, 0, [], 1)
        jobs = h.materialize()
        phases = h.encode(())
        idx, plan, roots = Index(), Plan(), 0
        for p in range(3):
            block = fold([e for job, t in zip(jobs, phases) if p == t for e in job], Counter())
            roots += len(block.roots)
            self.assertTrue(idx.execute(block))
            plan = compose(plan, block)
        self.assertEqual(plan, fold([e for job in jobs for e in job], Counter()))
        self.assertEqual(roots, sum(w for i, j, w in h.arcs)+h.offset)
        self.assertEqual(idx.work['write'], 2*h.offset)

    def test_limit(self):
        with self.assertRaises(ValueError):
            compile_history(2, 4, [], 16)
        h = compile_history(2, 4, [], 17)
        with self.assertRaises(OverflowError):
            h.materialize(1)
        with self.assertRaises(ValueError):
            h.price([0]*(h.pins[-1]+1))
