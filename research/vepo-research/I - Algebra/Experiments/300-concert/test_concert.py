import unittest

from concert import Concert


class Transactions(unittest.TestCase):
    def test_run(self):
        leaf = [0o120000, 'ff']
        row = [-1, 0, [['612f62', None, leaf]]]
        plan = Concert([[row]])
        cat = plan.catalog()
        direct = plan.run([])
        self.assertEqual(direct, Concert([[row]], cat).run([]))
        self.assertEqual(direct['tree'], [['612f62', leaf]])
        blocked = plan.run([['61', leaf]])
        self.assertFalse(blocked['accepted'])
        self.assertNotIn('write', blocked['work'])
        with self.assertRaises(ValueError):
            plan.run([], 1)
        with self.assertRaises(ValueError):
            Concert([[row], [row]])
        with self.assertRaises(ValueError):
            Concert([[row, row]])
        cat[0][1].pop()
        with self.assertRaises(ValueError):
            Concert([[row]], cat)

    def test_transient(self):
        leaf = [0o100644, 'ab']
        edges = [[-1, 0, [['61', None, leaf]]], [0, 1, [['61', leaf, None]]]]
        self.assertFalse(Concert([edges]).run([['61', leaf]])['accepted'])
        with self.assertRaises(ValueError):
            Concert([edges+[[-1, 1, []]]])
        with self.assertRaises(ValueError):
            Concert([]).run([['61', leaf], ['612f62', leaf]])
        with self.assertRaises(ValueError):
            Concert([[[-1, True, []]]])
