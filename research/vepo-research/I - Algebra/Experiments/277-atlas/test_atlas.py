import unittest
from atlas import build


class AtlasTest(unittest.TestCase):
    def test_join(self):
        spec = dict(jobs=[[[-1,1,['a']]],[[-1,1,['b']]],[[0,0,[]],[1,0,[]]],
                          [[2,1,['a']]],[[2,1,['b']]],[[3,0,[]],[4,0,[]]]],
                    target=['a','b'])
        rows,pick = build(spec)
        self.assertEqual(rows,[dict(cost=[2,1,0],routes=2,choices=[[-1,5,2]])])
        self.assertEqual(sorted(pick(0,[i]) for i in range(2)),[[0,2,4,5],[1,2,3,5]])
        self.assertRaises(ValueError,pick,0,[2])
        self.assertRaises(ValueError,build,spec,[])
        rows[0]['routes'] = True
        self.assertRaises(ValueError,build,spec,rows)

    def test_empty(self):
        rows,pick = build(dict(jobs=[],target=[]))
        self.assertEqual(rows,[dict(cost=[0,0,0],routes=1,choices=[])])
        self.assertEqual(pick(0,[]),[])
        self.assertEqual(build(dict(jobs=[],target=['a']))[0],[])
        self.assertEqual(build(dict(jobs=[[[-1,1,['x']]]],target=[]))[0],[])
