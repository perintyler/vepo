import unittest
from itertools import combinations

from probes import Study


ROWS = ((0, 1, 2, 3, 4, 5), (3, 2, 1, 0, 4, 5), (4, 5, 1, 0, 2, 3))


def observe(rows, zeros):
    return tuple(next((i for i in row if i in zeros), None) for row in rows)


class ProbeTests(unittest.TestCase):
    def test_promise_sensitive(self):
        self.assertIsNone(Study(6, 3, 3).collision(ROWS))
        a, b = Study(6, 0, 3).collision(ROWS)
        self.assertEqual((len(a), len(b)), (3, 2))
        self.assertEqual(observe(ROWS, a), observe(ROWS, b))

    def test_swap(self):
        rows = ((1, 2, 3), (3, 2), (), (1, 2, 3))
        study = Study(5, 3, 3)
        a, b = study.collision(rows)
        self.assertEqual(len(set(a) ^ set(b)), 2)
        self.assertEqual(observe(rows, a), observe(rows, b))
        self.assertGreater(study.interpret(rows, observe(rows, a)).completions, 1)

    def test_transcript(self):
        state = Study(6, 1, 3).interpret(((0, 1, 2), (4, 1, 3), (5,)), (1, 1, None))
        self.assertEqual(state.inspections, 5)
        self.assertEqual(state.hits, {1})
        self.assertEqual(state.unknown, (2, 3))
        self.assertEqual(state.completions, 4)

    def test_reject_invalid(self):
        study = Study(4, 1, 1)
        for rows, answers in (
            (((0,), (0,)), (None, 0)), (((0,), (1,)), (0, 1)),
            (((0, 1, 2, 3),), (None,)), (((0,),), (False,)), (((1,),), (0,)),
            (((4,),), (None,)), (((0, 0),), (0,)), (((True,),), (1,)), ((), (0,)),
        ):
            with self.assertRaises(ValueError):
                study.interpret(rows, answers)
        for bounds in ((0, 0, 0), (1, 0, 2), (1, True, 1), (2, 2, 1)):
            with self.assertRaises(ValueError):
                Study(*bounds)
        for zeros, blocks in (((), 0), ((1,), 5), ((0,), True), ((1, 1), 2)):
            with self.assertRaises(ValueError):
                study.simulate(zeros, blocks)

    def test_budget(self):
        with self.assertRaises(ValueError):
            Study(32, 2, 2).collision(((0,),) * 16)
        with self.assertRaises(ValueError):
            Study(32, 9, 9).worst()

    def test_degenerate(self):
        for z in (0, 5):
            study = Study(5, z, z)
            self.assertIsNone(study.collision(()))
            self.assertEqual(study.worst()[0].inspections, 0)
        self.assertIsNotNone(Study(5, 0, 5).collision(()))

    def test_peel(self):
        work, copies, rounds = Study(10, 5, 5).worst()
        self.assertEqual((work.inspections, copies.copies, len(rounds.batches)), (10, 5, 3))

    def test_screen(self):
        study = Study(9, 0, 5)
        for k in range(6):
            for zeros in combinations(range(9), k):
                trial = study.simulate(zeros, 2)
                self.assertLessEqual(len(trial.batches), 2)
                rows = answers = ()
                for batch, outcome in trial.batches:
                    self.assertEqual(observe(batch, zeros), outcome)
                    rows += batch
                    answers += outcome
                self.assertEqual(study.interpret(rows, answers).completions, 1)
