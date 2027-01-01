import unittest
from A import focus

class FocusTests(unittest.TestCase):
    def test_dependency(self):
        self.assertEqual(focus('x = 1\ny = x\nz = 3\n', ['y']), ((1, 1), (2, 2)))
    def test_missing(self):
        with self.assertRaises(ValueError): focus('x=1', ['q'])

if __name__ == '__main__': unittest.main()
