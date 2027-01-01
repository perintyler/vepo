import unittest
from B import windows, render

class WindowTests(unittest.TestCase):
    def test_join_cost(self):
        self.assertEqual(windows('a\nb\nc\n', [(1,1),(3,3)], 2), ((1,3),))
    def test_render(self):
        self.assertEqual(render('a\nb\n', ((2,2),)), ((2,4,'b\n'),))

if __name__ == '__main__': unittest.main()
