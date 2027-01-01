import unittest
from pivot import pivotal


def outcome(blocks, rank, x):
    s = ''.join(w[x>>i&1] for i,*w in blocks)
    return s[rank-1] if rank<=len(s) else 'U'


def oracle(n, blocks, rank):
    y = [outcome(blocks, rank, x) for x in range(1<<n)]
    result = []
    for bit in range(n):
        masks = [x for x,v in enumerate(y) if not x>>bit&1 and v!=y[x|(1<<bit)]]
        result.append((len(masks), min(masks,default=None)))
    return result


class TestPivot(unittest.TestCase):
    def test_unreachable(self):
        self.assertEqual(pivotal(1,[(0,'','P')],1)[0],[(1,0)])

    def test_distinct_prefixes(self):
        self.assertEqual(pivotal(1,[(0,'','P'),(0,'FP','FP')],2)[0],[(1,0)])

    def test_cancellation(self):
        self.assertEqual(pivotal(2,[(0,'','F'),(1,'PF','FP')],2)[0],
                         [(2,0),(2,0)])

    def test_tied(self):
        blocks = [(0,'F',''),(2,'','PP'),(0,'P','F'),(2,'F','P')]
        for r in range(1,8):
            for trim in (True,False):
                self.assertEqual(pivotal(4,blocks,r,trim=trim)[0],oracle(4,blocks,r))

    def test_repeated(self):
        for n in range(1,9):
            blocks = [(i,'','F') for i in range(n)]+[(i,'F','P') for i in
                     reversed(range(1,n))]+[(0,'FF','PF')]
            self.assertEqual(pivotal(n,blocks,n+1)[0],oracle(n,blocks,n+1))
