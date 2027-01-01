import unittest
from elide import Program
from guards import Leaf


class TestElide(unittest.TestCase):
    def test_recreate(self):
        x = Leaf(0o100755,b'x')
        p = b'a/b'
        s = Program({(-1,0):[(p,None,x)],(0,1):[(p,x,None)],(1,2):[(p,None,x)]})
        self.assertEqual(list(s.capacity.values()),[0,1,2])
        def run(*names):
            return s.execute(dict.fromkeys(names,x),(-1,0,1,2),s.capacity)[0]
        self.assertEqual(run(b'a/c'),{p:x,b'a/c':x})
        for q in (b'a',p,b'a/b/c'):
            self.assertIsNone(run(q))
        self.assertRaises(ValueError,s.execute,{},(-1,0,1),{},[(0,1),(-1,0)])

    def test_join(self):
        x = Leaf(0o120000,b'x')
        p = b'a/b'
        s = Program({(-1,0):[(p,None,x)],(0,1):[(p,x,None)],(-1,1):[],(1,2):[(p,None,x)]})
        self.assertEqual(s.capacity[1,2],0)
        self.assertIsNone(s.execute({p:x},(-1,1,2),s.capacity)[0])
        self.assertRaises(ValueError,Program,{(-1,0):[(b'a',None,x),(p,None,x)]})
        self.assertRaises(ValueError,Program,{(-1,0):[(p,None,x)],(0,1):[],(-1,1):[]})
