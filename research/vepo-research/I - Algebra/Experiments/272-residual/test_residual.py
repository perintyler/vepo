import unittest
from residual import TooWide,compile_routes


class ResidualTest(unittest.TestCase):
    def test_split(self):
        m = {(0,1):1,(0,2):0,(1,3):0,(2,3):0,
             (3,4):1,(3,5):0,(4,6):0,(5,6):0}
        self.assertRaises(TooWide,compile_routes,m,m,1)
        machine = compile_routes(m,m)
        self.assertEqual(len(machine.states[3]),2)
        self.assertEqual(machine.value((0,1,3,4,6)),1)
        self.assertEqual(machine.best(),(0,(0,1,3,5,6)))
        self.assertEqual(machine.best({e:-2*v for e,v in m.items()})[0],-3)

    def test_reject(self):
        self.assertRaises(ValueError,compile_routes,[(0,1),(2,3)],{(0,1):1,(2,3):0})
        self.assertRaises(ValueError,compile_routes,[(0,1)],{(0,1):-1})
