import unittest

from pathfloor import cuts, expand, layered
from synclabel import forbidden
from writer import abstract, strongest


class Threshold(unittest.TestCase):
    def test_private_readers(self):
        ps, m, w, prod, consumers = layered(2)
        top = abstract(ps, w, *strongest(ps, m))[0]
        read = dict.fromkeys(m, 0)
        for t, e in consumers.items():
            read[e] = t
        write = expand(ps, read, forbidden(ps, m)[0])
        ok, _ = cuts(ps, w, top, write, read)
        self.assertEqual([e for e in ok if not ok[e]], [consumers[3]])
        self.assertEqual(abstract(ps,w,write,read)[0][consumers[3]], 1)

    def test_failure(self):
        ps,m,w,_,_ = layered(1)
        top = abstract(ps,w,*strongest(ps,m))[0]
        with self.assertRaises(OverflowError):
            cuts(ps,w,top,m,m,limit=0)

    def test_layer_limit(self):
        with self.assertRaises(ValueError):
            layered(0)
