import unittest

from tolls import conflicts,respond,ranges


class Messages(unittest.TestCase):
    def test_integer(self):
        from localchoice import split
        m={(-1,0):1,(-1,1):0,(0,2):0,(1,2):0}
        w=split(m,2)[-1,2]
        self.assertEqual(conflicts([{}, {0:1}],w,m),[[2,1],[0,0],[0,0]])
        self.assertEqual(respond(w,m,[{}, {0:1}],dict.fromkeys(m,0)),(-1,1,2))

    def test_double(self):
        from localchoice import Window
        m={(-1,0):1,(-1,1):0,(0,2):0,(1,2):0,(2,3):1,(2,4):0,(3,5):0,(4,5):0}
        w=Window(-1,5,4,frozenset(m))
        self.assertEqual(ranges(w,m),(2,1))
        self.assertEqual(conflicts([{}, {0:1}],w,m),[[2,1],[2,1],[0,0]])
