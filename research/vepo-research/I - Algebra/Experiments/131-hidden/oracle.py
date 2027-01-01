from itertools import product,combinations
from math import prod
from random import Random
from collections import Counter
from hidden import learn
from staircase import evaluate,staircase
rng=Random(131)
def parts(g):
    if not g:
        yield ()
        return
    v=g[-1]
    for p in parts(g[:-1]):
        yield p+((v,),)
        for j,b in enumerate(p):
            yield p[:j]+(b+(v,),)+p[j+1:]
C=Counter()
for rep in range(360):
    n=rng.randint(2,5)
    d=2+rep%3
    sizes=[2+(i==0 and rep%4==0) for i in range(n)]
    terms={tuple((i,rng.randrange(1,sizes[i])) for i in g):rng.choice((-1,1))
           for k in range(1,d+1) for g in combinations(range(n),k) if rng.randrange(3)==0}
    vals={x:evaluate(terms,x) for x in product(*(range(k) for k in sizes))}
    best=min(vals.values())
    W=[x for x,v in vals.items() if v==best]
    def choose(score):
        rng.shuffle(W)
        return max(W,key=lambda x:evaluate(score,x))
    z=learn(sizes,d,choose)
    a=staircase(sizes,terms,choose)
    assert z.blocks==a.blocks
    assert z.calls<=2*z.rank+2
    assert all(z.accepts(x)==(v==best) for x,v in vals.items())
    for p in parts(tuple(range(n))):
        assert (prod(len({tuple(x[i] for i in b) for x in W}) for b in p)==len(W))==all(
            any(set(g)<=set(b) for b in p) for g in z.blocks)
        C.update(partitions=1)
    C.update(cases=1,profiles=len(vals),hidden=z.calls,known=a.calls,rows_scanned=len(W)*(a.calls+z.calls))
print(C)
