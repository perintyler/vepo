from collections import Counter
from random import Random
import unittest
from rank import search, support


def hidden(n):
    return ([(i,'','F') for i in range(n)] +
            [(i,'F','P') for i in reversed(range(1,n))] + [(0,'FF','PF')])


def oracle(blocks,r,scores,budget):
    answers = []
    points = {}
    for x in range(1<<len(scores)):
        s = ''.join(pair[x>>i&1] for i,*pair in blocks)
        v = s[r-1] if len(s)>=r else 'U'
        answers.append(v)
        if v=='P':
            picked = [p for i,p in enumerate(scores) if x>>i&1]
            cost = sum(c for c,_ in picked)
            val = sum(g for _,g in picked)
            if cost<=budget:
                points[cost] = min(points.get(cost,(-val,x)),(-val,x))
    frontier = [(c,-g,x) for c,(g,x) in sorted(points.items())
                if all(k>=c or h>g for k,(h,_) in points.items())]
    active = [i for i in range(len(scores)) if any(
        answers[x]!=answers[x^(1<<i)] for x in range(len(answers)))]
    return answers, frontier, active


def generated():
    rng = Random(231)
    for case in range(80):
        n = rng.randrange(1,9)
        def word():
            return ''.join(rng.choices('PF', k=rng.randrange(4)))
        blocks = [(rng.randrange(n),word(),word()) for _ in range(rng.randrange(10))]
        scores = [(rng.randrange(4),rng.randrange(-4,6)) for _ in range(n)]
        yield str(case),blocks,rng.randrange(1,13),scores,rng.randrange(9)


def check(data):
    name,blocks,r,scores,budget = data
    n = len(scores)
    y,front,active = oracle(blocks,r,scores,budget)
    dist,chosen,work = search(blocks,r,scores,budget)
    independent,other,slow = search(blocks,r,scores,budget,shared=False)
    bits,joint = support(n,blocks,r)
    assert Counter(y)==Counter(dist)==Counter(independent)
    assert front==chosen==other
    assert active==bits
    return dict(name=name,n=n,rank=r,counts=dist,optimal=front,active=bits,
                shared=work,separate=slow,joint=joint),y


class TestRank(unittest.TestCase):
    def test_generated(self):
        for case in generated():
            with self.subTest(case=case[0]):
                check(case)

    def test_hidden(self):
        for n in range(1,10):
            row,y = check(('hidden',hidden(n),n+1,[(1,1)]*n,8))
            for x,v in enumerate(y):
                w = x.bit_count()
                self.assertEqual(v, 'P' if w and x>>(w-1)&1 else 'F')

    def test_marginal(self):
        row,y = check(('xor',[(0,'','F'),(1,'PF','FP')],2,[(0,-1),(0,-1)],0))
        self.assertEqual(y,list('FPPF'))
        self.assertEqual(row['optimal'],[(0,-1,1)])
        self.assertEqual(row['active'],[0,1])

    def test_absent(self):
        row,y = check(('end',[(0,'','P'),(0,'P','F')],2,[(0,1)]*2,0))
        self.assertEqual(y,list('UFUF'))
        self.assertEqual(row['active'],[0])
