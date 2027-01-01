import unittest
from D import locate, translate

class LocateTests(unittest.TestCase):
    def test_unique(self):
        self.assertEqual(locate('abc', ['a','c']), (0,2))
    def test_ambiguous(self):
        with self.assertRaises(ValueError): locate('aaa', ['a'])
    def test_translate(self):
        self.assertEqual(translate('abc', 'xabc', [(1,3)]), ((2,4),))

if __name__ == '__main__': unittest.main()
