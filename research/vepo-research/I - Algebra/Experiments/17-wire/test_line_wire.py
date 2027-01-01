import unittest
from itertools import combinations
from math import comb

from line_wire import GAP, RANK, OLD, ONE, THREE, _colex, _size, apply, encode, decode

MODES = (GAP, RANK, OLD, ONE, THREE)


class TestWire(unittest.TestCase):
    def test_all_small_ranks(self):
        for m in range(13):
            for h in range(m+1):
                seen = set()
                for row in combinations(range(m),h):
                    value = _colex(m,h,points=row)
                    self.assertEqual(value, sum(comb(t,i+1) for i,t in enumerate(row)))
                    self.assertEqual(_colex(m,h,value=value), list(row))
                    seen.add(value)
                self.assertEqual(seen,set(range(comb(m,h))))
        self.assertEqual(_colex(6,3,points=[1,2,5]),12)
        self.assertEqual([_size(x) for x in (1,2,255,256,257,65536)], [0,1,1,1,2,2])

    def test_stream(self):
        source = b'a\nx\na\nx\nend'
        for changes in ([],[(0,0,b'')],[(0,1,b'x'),(2,1,b'a\n'),(5,0,b'!')],
                        [(5,0,b'!')],[(1,4,b'')],[(i,0,b'a') for i in range(6)]):
            for mode in MODES:
                frame=encode(source,changes,mode)
                self.assertEqual(decode(source,frame),changes)
                for i in range(len(frame)):
                    with self.assertRaises(ValueError):
                        decode(source,frame[:i])
                with self.assertRaises(ValueError):
                    decode(source,frame+b'\0')
        self.assertEqual(apply(source, [(1,4,b'')]), b'a\n')
        for mode in MODES:
            self.assertEqual(decode(b'',encode(b'',[(0,0,b'x')],mode)),[(0,0,b'x')])
            with self.assertRaises(ValueError):
                encode(source,[(0,1,b''),(1,1,b'')],mode)

    def test_corrupt(self):
        with self.assertRaises(ValueError):
            decode(b'a',bytes([RANK,1,0,0,2]))
        with self.assertRaises(ValueError):
            decode(b'a',bytes([OLD,1,0,0,0]))
        with self.assertRaises(ValueError):
            decode(b'a',bytes([GAP,128,0]))
        with self.assertRaises(ValueError):
            decode(b'a',bytes([77,0]))

    def test_varint_edges(self):
        source=b'a\n'*4096
        for p in (0,127,128,4096):
            changes=[(p,0,b'')]
            frames=[encode(source,changes,m) for m in MODES]
            for frame in frames:
                self.assertEqual(decode(source,frame),changes)
            self.assertEqual(len(frames[RANK])-len(frames[GAP]), int(p<128))


if __name__=='__main__':
    unittest.main()
