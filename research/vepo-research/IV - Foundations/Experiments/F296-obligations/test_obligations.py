import unittest

from obligations import Obligations


class ObligationTests(unittest.TestCase):
    def test_first_clause_is_not_enough(self):
        instance = Obligations(2, (((0,), (1,)), ((0,),)))
        self.assertEqual(instance.solve((0, 1)).conflict, (0,))
        self.assertIsNone(instance.solve((0,)).word)
        word = instance.solve((1,)).word
        self.assertTrue(instance.accepts((1,), word))
        self.assertFalse(instance.accepts((0,), word))

    def test_shared_groups(self):
        system = Obligations(4, (((0, 1), (1, 2), (3,)),))
        self.assertEqual(system.solve((0, 1, 2, 3)).conflict, (1, 3))
        self.assertEqual(system.solve((0, 2, 3)).conflict, (0, 2, 3))
        self.assertNotEqual(system.requests[0], system.requests[1])
        word = system.solve((0, 2)).word
        self.assertTrue(system.accepts((0, 2), word))
        self.assertFalse(system.accepts((0, 2, 3), word))
        self.assertFalse(system.accepts((), word[:-1]))
        self.assertFalse(system.accepts((), "?" + word[1:]))
        self.assertFalse(system.accepts((), word[1] + word[0] + word[2:]))

    def test_disjoint_rows(self):
        system = Obligations(3, (((2,), (1,), (0,)),))
        self.assertEqual(len(system.failures), 7 * (9 + 3 * 8))
        positives = set(system.fixed).union(*system.requests)
        self.assertTrue(positives.isdisjoint(dict(system.failures)))
        for skip in range(3):
            pick = tuple(i for i in range(3) if i != skip)
            self.assertTrue(system.accepts(pick, system.solve(pick).word))

    def test_isolated(self):
        instance = Obligations(4, ())
        self.assertEqual(len(set(instance.requests)), 4)
        order = instance.solve((0, 1, 2, 3)).word
        self.assertTrue(instance.accepts((3, 2, 0, 1), order))
        self.assertTrue(instance.accepts((), order))

    def test_limits(self):
        for size, clauses in [
            (True, ()), (129, ()), (1, ((),)), (1, (((),),)),
            (2, (((1, 1),),)), (2, (((0, 2),),)), (2, (((True,),),)),
            (2, (((0,),) * 513,)), (128, ((tuple(range(128)),) * 33,)),
        ]:
            with self.assertRaises(ValueError):
                Obligations(size, clauses)
        with self.assertRaises(ValueError):
            Obligations(1, ()).solve((0, 0))
