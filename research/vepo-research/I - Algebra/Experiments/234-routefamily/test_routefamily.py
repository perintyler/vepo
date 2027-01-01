import unittest

from rechain import chain
from routefamily import families, relax


def parallel(n):
    # Source, n pairs of outgoing jobs and matched arrivals, sink.
    size = 4*n+2
    t = [0]
    d = [1 << i for i in range(size)]
    for i in range(n):
        t.extend([i, i, i+1, i+1])
        for j in (4*i+1, 4*i+2):
            d[j+2] |= 1 << j
    d[-1] |= 1
    return tuple(d), t+[n], range(size)


class RouteFamilies(unittest.TestCase):
    def test_growth(self):
        for i in range(1, 6):
            args = parallel(i)
            rows, work = families(*args, chain(*args), 10000)
            self.assertEqual(list(map(len, rows)), [2**i])

    def test_capped(self):
        self.assertFalse(relax(*parallel(3), budget=2).exact)
        self.assertFalse(relax(*parallel(3), limit=2).exact)

    def test_empty(self):
        self.assertEqual(relax([], [], ()).height, 0)
