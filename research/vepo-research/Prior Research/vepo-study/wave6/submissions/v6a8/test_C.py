import unittest
from C import plan

class PlanTests(unittest.TestCase):
    def test_simultaneous(self):
        self.assertEqual(plan({'a': 'ab'}, [('a','a','x'),('a','b','y')]), (('a','xy'),))
    def test_ambiguous_basename(self):
        with self.assertRaises(ValueError): plan({'x/a':'1','y/a':'2'}, [('a','1','3')])

if __name__ == '__main__': unittest.main()
