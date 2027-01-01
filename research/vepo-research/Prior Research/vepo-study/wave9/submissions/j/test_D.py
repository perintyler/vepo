import unittest

from D import explain


class ExplainTests(unittest.TestCase):
    def test_repairs_and_saved_signal(self):
        signals = [((0, 1), 4, -3), ((1,), 2, 8)]
        rules = [((0, 1), 'PUPF')]
        self.assertEqual(explain(2, signals, rules, 3),
                         ('F', 6, 5, (('P', 0, 0), ('U', 6, 5))) )

    def test_empty_rows_and_unselected(self):
        self.assertEqual(explain(2, [((), 7, 9), ((1,), 3, 4)],
                                 [((), 'U')], 2),
                         ('U', 3, 4, (None, ('U', 3, 4))) )

    def test_multiple_rules_aggregate(self):
        self.assertEqual(explain(1, [], [((0,), 'UF'), ((0,), 'PP')], 1),
                         ('F', 0, 0, (('U', 0, 0),)))


if __name__ == '__main__':
    unittest.main()
