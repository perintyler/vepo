from staircase import staircase,evaluate,polynomial
from teams import factor
from itertools import combinations,product
from random import Random
from collections import Counter
from math import prod
rng=Random(130)
def partitions(n):
    if n==0:
        yield ()
        return
    for p in partitions(n-1):
        yield p+((n-1,),)
        for j,v in enumerate(p):
            yield p[:j]+(v+(n-1,),)+p[j+1:]
cache={n:list(partitions(n)) for n in range(7)}
C=Counter()
for rep in range(600):
    n=rng.randint(2,5)
    dims=[2+rng.randrange(2) if i<2 else 2 for i in range(n)]
    arity=2+rep%3
    f=[]
    pair=[]
    for k in range(1,min(arity,n)+1):
        for g in combinations(range(n),k):
            if rng.randrange(5)>=2:continue
            table={a:rng.randint(-1,1) for a in product(*(range(dims[i]) for i in g))}
            f.append((g,table.__getitem__))
            if k==2:pair.append((*g,[[table[a,b] for b in range(dims[g[1]])] for a in range(dims[g[0]])]))
    poly=polynomial(dims,f)
    vals={x:sum(c(tuple(x[i] for i in g)) for g,c in f)
          for x in product(*(range(d) for d in dims))}
    assert all(evaluate(poly,x)==v for x,v in vals.items())
    best=min(vals.values())
    W=[x for x,v in vals.items() if v==best]
    def choose(scores):
        rng.shuffle(W)
        return max(W,key=lambda x:evaluate(scores,x))
    result=staircase(dims,poly,choose)
    if arity==2:
        control=factor(dims,pair,lambda scores:max(W,key=lambda x:sum(row[a] for row,a in zip(scores,x))))
        assert control.blocks==result.blocks
    assert result.calls<=2*result.rank+2
    for m,rhs in result.rules.items():
        assert all(evaluate({m:1},x)==evaluate(rhs,x) for x in W)
    assert all(evaluate(result.reduced,x)==best for x in W)
    for part in cache[n]:
        cardinality=prod(len({tuple(x[i] for i in b) for x in W}) for b in part)
        coarser=all(any(set(a)<=set(b) for b in part) for a in result.blocks)
        assert (cardinality==len(W))==coarser
    C.update(instances=1,profiles=len(vals),ties=len(W)>1,partitions=len(cache[n]),calls=result.calls,
             cubic=max(map(len,poly),default=0)==3,quartic=max(map(len,poly),default=0)==4)
print(C)
