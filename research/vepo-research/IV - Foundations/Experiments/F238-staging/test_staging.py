import unittest

from staging import Cost, choose, run, simulate, worst


class StagingTest(unittest.TestCase):
    def test_first_only(self):
        calls = []

        def probe(mask):
            calls.append(mask)
            return ((True, True), (False, True))

        first = ((1, 2),) * 2
        trial = run(first, probe)
        self.assertEqual(calls, [first])
        self.assertEqual(trial.values, (1, 2))
        self.assertEqual(trial.cost, Cost(4, 12, 20))
        self.assertEqual(worst(first).cost.shared, 12)

    def test_skipped_initial_rows(self):
        first = ((), (), (1,))
        trial = simulate(first, (1, 1, 1))
        self.assertEqual(trial.cost, Cost(1, 4, 4))
        self.assertEqual(trial.second, ((), (), ()))
        other = simulate(first, (1, 2, 4))
        self.assertEqual(other.second, ((1, 2, 3), (1, 2, 3), (2, 3)))
        self.assertEqual(other.cost.shared, 24)

    def test_three_rows(self):
        result = choose(3)
        self.assertEqual(result.cost.shared, 20)
        self.assertEqual(simulate(result.first, result.values), result)
        self.assertEqual(worst(((),) * 3).cost.shared, 24)

    def test_bad_tables(self):
        for values in ((0, 1), (2, 1), (1, True), (1,), (1, 4)):
            with self.assertRaises(ValueError):
                simulate(((), ()), values)
        for first in ((), ((),) * 65, ((2,),), ((True,),), ((1, 1),), ((2, 1), ())):
            with self.assertRaises(ValueError):
                worst(first)

    def test_bad_answers(self):
        for result in (((),), ((1,), (True,)), ((False,), (True,)), [[False], [False]]):
            with self.assertRaises(ValueError):
                run(((1,), (1,)), lambda mask: result)
        with self.assertRaises(ValueError):
            run(((), ()), lambda mask: ((True, False), (True, True)))

    def test_anchor_menu(self):
        chosen = choose(12)
        self.assertLess(chosen.cost.shared, 2 * 12 * 13)
        self.assertEqual(chosen, worst(chosen.first))
        self.assertEqual(choose(1).cost, Cost(1, 4, 4))
