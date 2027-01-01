import unittest
from itertools import combinations

from edit_index import EditIndex, ReadPlan, Unavailable


class EditIndexTests(unittest.TestCase):
    def test_every_triple_and_undo(self):
        for width in (6, 8, 10):
            index = EditIndex(width)
            for k in range(4):
                for edits in combinations(range(index.size), k):
                    for site in edits:
                        index.transition(site, now_changed=True)
                    plan = ReadPlan(index.first_batch())
                    self.assertLessEqual(len(plan.addresses), width)
                    self.assertEqual(plan.decode(index.second_batch(plan)), edits)
                    for site in reversed(edits):
                        index.transition(site, now_changed=False)
                    self.assertEqual(index.first_batch(), (0,) * width)

    def test_more_than_three_and_partial_reversion(self):
        index = EditIndex(12)
        # Two active groups, with a shared parity address.
        for i in (0, 1, 2, 3, 24, 25):
            index.transition(i, now_changed=True)
        self.assertEqual(index.first_batch()[0], 2)
        self.assertEqual(index.recover(), (0, 1, 2, 3, 24, 25))
        index.transition(0, now_changed=False)
        self.assertEqual(index.first_batch()[0], 1)
        self.assertEqual(index.recover(), (1, 2, 3, 24, 25))

    def test_cycle_has_two_explanations(self):
        def observe(edits):
            index = EditIndex(10)
            for i in edits:
                index.transition(i, now_changed=True)
            plan = ReadPlan(index.first_batch())
            with self.assertRaisesRegex(Unavailable, "cycle"):
                index.recover()
            return plan.first, index.second_batch(plan)

        self.assertEqual(observe((1, 18, 4, 23)), observe((2, 22, 3, 19)))

    def test_refuse_over_budget_or_inconsistent(self):
        with self.assertRaisesRegex(Unavailable, "budget"):
            ReadPlan((1,)*4 + (0,)*8)
        plan = ReadPlan((2, 0, 0, 0, 0, 0))
        with self.assertRaisesRegex(Unavailable, "disagree"):
            plan.decode((0, 0))
        with self.assertRaises(ValueError):
            plan.decode((1,))
        with self.assertRaises(ValueError):
            plan.decode((1, True))
        with self.assertRaises(ValueError):
            EditIndex(8).second_batch(plan)

    def test_inputs(self):
        for width in (0, 2, 5, True, 6.0):
            with self.assertRaises(ValueError):
                EditIndex(width)
        for bad in ([1]*6, (True,)*6, (-1,)*6):
            with self.assertRaises(ValueError):
                ReadPlan(bad)
        index = EditIndex(6)
        for i, changed in ((-1, True), (index.size, False), (0, False), (1, 1)):
            with self.assertRaises(ValueError):
                index.transition(i, now_changed=changed)
        self.assertEqual(index.recover(), ())
