from collections import defaultdict
from itertools import combinations, product
import unittest

from change_plan import ChangePlan


class ChangeTests(unittest.TestCase):
    def audit(self, n, edges):
        fibers = defaultdict(list)
        for state in product(((0, 0), (0, 1), (1, 0), (1, 1)), repeat=len(edges)):
            counts = [0] * n
            for (u, v), (a, b) in zip(edges, state):
                counts[u] += a
                counts[v] += b
            fibers[tuple(counts), tuple(a ^ b for a, b in state)].append(state)

        for (counts, parity), states in fibers.items():
            plan = ChangePlan(edges, counts, parity)
            variable = tuple(i for i in range(len(edges))
                             if len({s[i] for s in states}) > 1)
            self.assertEqual(plan.variable, variable)
            valid = set()
            for state in states:
                reply = tuple(state[i][0] for i in plan.probes)
                self.assertEqual(plan.decode(reply), state)
                valid.add(reply)
            for reply in product((0, 1), repeat=len(plan.probes)):
                if reply not in valid:
                    with self.assertRaises(ValueError):
                        plan.decode(reply)

    def test_all_four_group_states(self):
        self.audit(4, tuple(combinations(range(4), 2)))

    def test_two_triangles_sharing_one_group(self):
        self.audit(5, ((0, 1), (1, 2), (0, 2), (0, 3), (3, 4), (0, 4)))

    def test_jointly_impossible(self):
        edges = ((0, 2), (1, 2), (0, 3), (0, 4), (1, 3), (1, 4))
        plan = ChangePlan(edges, (1, 2, 1, 1, 1), (1,) * 6)
        self.assertEqual(plan.variable, tuple(range(6)))
        self.assertEqual(plan.probes, (4, 5))
        for reply in ((0, 1), (1, 0), (1, 1)):
            self.assertEqual(plan.decode(reply)[4][0], reply[0])
        for bad in ((0, 0), (True, 1), (1,), (0, 2), [0, 1]):
            with self.assertRaises(ValueError):
                plan.decode(bad)

    def test_validation(self):
        self.assertEqual(ChangePlan((), (), ()).decode(()), ())
        edge = ((0, 1),)
        self.assertEqual(ChangePlan(edge, (0, 1), (1,)).decode(()), ((0, 1),))
        for edges in (edge * 2, ((1, 0),), ((0, 0),), ((0, 2),), ((False, 1),)):
            with self.assertRaises(ValueError):
                ChangePlan(edges, (0, 0), (0,) * len(edges))
        for counts, parity in (((1, 1), (1,)), ((0, 1), (0,)), ((2, 2), (0,)),
                               ((1, 0), (True,)), ((0, -1), (1,)), ((1, 1), ())):
            with self.assertRaises(ValueError):
                ChangePlan(edge, counts, parity)
