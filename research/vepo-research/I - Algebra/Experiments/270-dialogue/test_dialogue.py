import unittest
from itertools import product
from dialogue import Dialogue


class DialogueTest(unittest.TestCase):
    def test_code(self):
        for ds in ([],[0,1],[2,4,7,3],[6]*4):
            c = Dialogue(ds)
            xs = list(product(*(range(p+s) for p,s in c.options)))
            bits = [c.encode(x) for x in xs]
            self.assertEqual([c.decode(b) for b in bits],xs)
            ordered = sorted(bits)
            self.assertFalse(any(y.startswith(x) for x,y in zip(ordered,ordered[1:])))
            self.assertEqual(c.leaves,sum(1<<(c.depth-len(x)) for x in bits))

    def test_sparse(self):
        c = Dialogue([2]*100)
        self.assertEqual(c.depth,159)
        x = (1,0)*50
        self.assertEqual(c.decode(c.encode(x)),x)
        self.assertRaises(ValueError,c.decode,'00')
        self.assertRaises(ValueError,Dialogue,[-1])
