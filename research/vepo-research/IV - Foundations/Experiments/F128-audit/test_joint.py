from fractions import Fraction as Q
from itertools import product
import unittest

from ancestry import plan
from joint import certify, verify


class JointTests(unittest.TestCase):
    def test_branch_specific_improvement(self):
        tree = (0, 0, 1, 1, 2)
        p = Q(5, 8)
        common = ((Q(1), Q(1, 2), Q(0)),) * 3
        self.assertEqual(verify(tree, p, 2, common), Q(1546, 4096))
        rows = certify(tree, p, 2)
        self.assertEqual(verify(tree, p, 2, rows), Q(1521, 4096))
        # An attaining joint law, indexed by the hit mask.
        law = (1521, 0, 0, 975, 375, 600, 600, 25)
        self.assertEqual(sum(law), 4096)
        for mask, target in [(1, 1600), (2, 1600), (4, 1600),
                             (3, 1000), (5, 625), (6, 625)]:
            self.assertEqual(sum(x for i, x in enumerate(law) if i & mask == mask), target)

    def test_stars(self):
        for k, target in enumerate([Q(1, 2), Q(1, 6), Q(1, 8), Q(1, 16)], 1):
            args = ((0,) * 4, Q(1, 2), k)
            self.assertEqual(verify(*args, certify(*args)), target)

    def test_direct_enumeration(self):
        for tree in [(0,), (0, 1, 2), (0, 1, 1, 1), (0, 0, 2, 1, 2, 1),
                     (0, 0, 1, 2, 1, 1, 1)]:
            leaves = sorted(set(range(1, len(tree) + 1)).difference(tree))
            n = len(leaves)
            p = Q(2, 3)
            for k in range(1, n + 1):
                rows = certify(tree, p, k)
                misses = residual = Q(0)
                for bits in product((0, 1), repeat=len(tree)):
                    alive = [1]
                    for bit, parent in zip(bits, tree):
                        alive.append(bit * alive[parent])
                    hits = [i for i, leaf in enumerate(leaves) if alive[leaf]]
                    w = p**sum(bits) * (1 - p)**(len(bits) - sum(bits))
                    score = sum(rows[i][len(hits) - 1] for i in hits)
                    self.assertLessEqual(score, bool(hits))
                    residual += w * (1 - score)
                    if not hits:
                        misses += w
                upper = verify(tree, p, k, rows)
                self.assertEqual(upper, residual)
                self.assertGreaterEqual(upper, misses)
                if k == n:
                    self.assertEqual(upper, misses)

    def test_planned_tree(self):
        p = Q(3, 5)
        design = plan(2, 6, p)
        args = (design.parents, p, len(design.leaves))
        self.assertEqual(verify(*args, certify(*args)), design.failure)

    def test_wrong_degree_and_hidden_subset(self):
        tree = (0,) * 3
        p = Q(1, 2)
        nonlinear = ((Q(0), Q(0), Q(1, 3)),) * 3
        for rows in [nonlinear, ((Q(1),) * 3,) * 2 + ((Q(-1),) * 3,),
                     ((Q(0),) * 2,) * 3, ((0,) * 3,) * 3, ()]:
            with self.assertRaises(ValueError):
                verify(tree, p, 2, rows)

    def test_invalid_plans(self):
        for tree in [(), (1,), (False,), (0, 0, 1), (0,) * 65, [0]]:
            with self.assertRaises(ValueError):
                certify(tree, Q(1, 2), 1)
        for p, k in [(Q(1), 1), (.5, 1), (Q(1, 2), True), (Q(1, 2), 2)]:
            with self.assertRaises(ValueError):
                certify((0,), p, k)
