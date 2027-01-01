import unittest
from D import explain

class Tests(unittest.TestCase):
    def test_signal_loss_and_rule_repair(self):
        # Current 11 selects both bits: table index 3 is F; removing either repairs to P.
        self.assertEqual(explain(2, [((0,), 2, 5), ((0, 1), 7, -4)],
                                 [((0, 1), 'PPPF')], 3),
                         ('F', 9, 1, (('P', 2, 5), ('P', 0, 0)))

    def test_unselected_and_empty_rule(self):
        self.assertEqual(explain(2, [((1,), 3, -2)], [ ((), 'U') ], 1),
                         ('U', 0, 0, (('U', 0, 0), None))

if __name__ == '__main__':
    unittest.main()
