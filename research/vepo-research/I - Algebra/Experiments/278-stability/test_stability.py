import unittest
from stability import Region


class TestStability(unittest.TestCase):
    def test_tie(self):
        s = dict(jobs=[[[-1,2,[]]],[[-1,2,[]]],[[0,0,[]],[1,0,[]]]],target=[])
        r = Region(s,[(2,2,0)])
        self.assertEqual(r.stable({(-1,0):(2,5)}),(True,False))
        self.assertEqual(r.stable({(-1,0):(2,5),(-1,1):(2,3)}),(False,False))
        self.assertEqual(r.stable({(-1,0):(1,2)}),(False,False))
        self.assertRaises(ValueError,r.stable,{(-1,0):(3,4)})

    def test_new_tie(self):
        s = dict(jobs=[[[-1,3,[]]],[[-1,2,[]]],[[0,0,[]],[1,0,[]]]],target=[])
        r = Region(s,[(2,2,0)])
        self.assertEqual(r.stable({(-1,0):(2,5)}),(True,False))
