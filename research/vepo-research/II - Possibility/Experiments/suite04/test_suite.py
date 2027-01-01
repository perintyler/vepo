from random import Random
from collections import Counter
from suite import suite
import unittest


def answer(blocks, tests, x):
    lines = [s for bit,z,o in blocks for s in (o if x>>bit&1 else z)]
    if any(r<=len(lines) and lines[r-1]!=w for r,w in tests):
        return 'F'
    return 'U' if any(r>len(lines) for r,_ in tests) else 'P'


def random_cases():
    rng=Random(4804)
    for k in range(60):
        n=rng.randrange(1,9)
        def word():
            return ''.join(rng.choices('ab',k=rng.randrange(4)))
        blocks=[(rng.randrange(n),word(),word()) for _ in range(rng.randrange(1,11))]
        tests=[(rng.randrange(1,15),rng.choice('ab')) for _ in range(rng.randrange(12))]
        scores=[(rng.randrange(4),rng.randrange(-3,6)) for i in range(n)]
        yield str(k),blocks,tests,scores,rng.randrange(9)


def compare(case):
    name,blocks,tests,scores,budget=case
    n=len(scores)
    y=[answer(blocks,tests,x) for x in range(1<<n)]
    best={}
    for x,v in enumerate(y):
        if v!='P':
            continue
        chosen=[score for i,score in enumerate(scores) if x>>i&1]
        c=sum(cost for cost,_ in chosen)
        g=sum(gain for _,gain in chosen)
        if c<=budget:
            best[c]=min(best.get(c,(-g,x)),(-g,x))
    f=[(c,-v,x) for c,(v,x) in sorted(best.items()) if
       all(k>=c or t>v for k,(t,_) in best.items())]
    a,b,w=suite(*case[1:])
    c,d,s=suite(*case[1:],share=False)
    assert Counter(y)==Counter(a)==Counter(c)
    assert b==f==d
    return y,dict(name=name,n=n,tests=len(tests),dist=a,f=b,work=w,separate=s)


def hard(n,k):
    blocks=[(i,'','F') for i in range(n)]+[(i,'F','P') for i in
           reversed(range(1,n))]+[(0,'FF','PF')]
    blocks += [(n+i,'F'*(n+1),'P'*(n+1)) for i in range(k)]
    tests=[(n+1,'P')]+[(2*n+2+i*(n+1),'P') for i in range(k)]
    return 'hard',blocks,tests,[(1,1)]*n+[(0,0)]*k,8


def formula(n,clauses):
    blocks=[]
    tests=[]
    for j,clause in enumerate(clauses):
        tests.append((10*j+4,'P'))
        triples=[(abs(x)-1,'P','PP') if x>0 else (abs(x)-1,'PP','P')
                 for x in clause]
        blocks.extend(triples)
        blocks.append((0,'F','F'))
        blocks.extend((i,o,z) for i,z,o in triples)
    return 'clauses',blocks,tests,[(0,1)]*n,8


class TestSuite(unittest.TestCase):
    def test_random(self):
        for case in random_cases():
            compare(case)

    def test_hidden(self):
        y,row=compare(hard(6,4))
        self.assertEqual(row['work']['dimension'],1)
        self.assertEqual(row['dist']['P'],32)

    def test_formula(self):
        clauses=[(1,-2,3),(-1,-1,-1),(3,3,-3),(2,2,2)]
        y,row=compare(formula(3,clauses))
        for x,v in enumerate(y):
            self.assertEqual(v=='P',all(any((x>>(abs(i)-1)&1)==(i>0)
                                             for i in clause) for clause in clauses))

    def test_missing_conflict(self):
        y,_=compare(('bad',[(0,'','a')],[(1,'a'),(1,'b'),(2,'b')],[(0,-1)],0))
        self.assertEqual(y,['U','F'])
