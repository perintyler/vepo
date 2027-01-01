import unittest
from acceleration import accelerate
from stability import Region


class TestAcceleration(unittest.TestCase):
    def test_slack(self):
        s = dict(jobs=[[[-1,3,['a']]],[[0,2,['a']]],[[1,4,['b']]]],target=['a','b'])
        r = Region(s,[(9,5,1)])
        self.assertEqual(accelerate(r)[0],{(-1,0):1})
        self.assertEqual(accelerate(r,{(0,1):2})[0],{(0,1):1})
        self.assertRaises(ValueError,accelerate,r,{(0,1):3})

    def test_no_common(self):
        s = dict(jobs=[[[-1,2,['a']]],[[-1,2,['a']]],[[0,1,[]],[1,1,[]]]],target=['a'])
        self.assertEqual(accelerate(Region(s,[(3,2,0)]))[0],{})
