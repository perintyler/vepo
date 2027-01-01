import unittest

from crosscost import interactions, minimize
from localchoice import split


def choices(rows):
    m = {}
    for i,row in enumerate(rows):
        for a in (0,1):
            m[3*i-1,3*i+a] = row[a]
            m[3*i+a,3*i+2] = 0
    return split(m,3*len(rows)-1),m


class Cost(unittest.TestCase):
    def test_cancel(self):
        w,m = choices([(0,3),(1,2)])
        self.assertFalse(any(interactions(w,m).values()))
        self.assertEqual(minimize(w,m)[:2],(0,2))

    def test_conflict(self):
        w,m = choices([(1,2),(2,1)])
        self.assertTrue(all(interactions(w,m).values()))
        self.assertEqual(minimize(w,m)[:2],(0,2))
        with self.assertRaises(OverflowError):
            minimize(w,m,limit=3)

    def test_fixed(self):
        m={(-1,0):1,(0,1):1}
        self.assertEqual(minimize(split(m,1),m),(1,1,(0,1),0))
