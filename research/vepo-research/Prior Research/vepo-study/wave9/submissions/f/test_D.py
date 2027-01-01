import unittest
from D import explain

class TestExplain(unittest.TestCase):
    def test_repairs_and_values(self):
        signals = [((0, 1), 7, -3)]
        rules = [((0, 1), 'FFPP')]
        self.assertEqual(explain(2, signals, rules, 1),
                         ('F', 7, -3, (('F', 7, -3), None)))
        self.assertEqual(explain(2, signals, rules, 3),
                         ('P', 7, -3, (('F', 7, -3), ('F', 7, -3)))

    def test_empty_rule(self):
        self.assertEqual(explain(0, [], [((), 'U')], 0), ('U', 0, 0, ()))

if __name__ == '__main__':
    unittest.main()
