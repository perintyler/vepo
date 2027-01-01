from probes import discover
from teams import factor
from itertools import combinations,product
from random import Random
from collections import Counter
from math import prod
rng=Random(129)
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
for rep in range(2100):
    n=rng.randint(1,6)
    dims=[rng.randint(1,3) if rep%3 else 2 for _ in range(n)]
    unary=[[rng.randrange(-1,2) if rep%2 else 0 for _ in range(k)] for k in dims]
    terms=[(i,j,[[rng.randrange(-1,2) for _ in range(dims[j])] for _ in range(dims[i])])
            for i,j in combinations(range(n),2) if rng.randrange(2)]
    if terms and rep%5==0:
        i,j,c=terms[-1]
        terms.append((i,j,[[-v for v in r] for r in c]))
    vals={x:sum(c[a] for c,a in zip(unary,x))+sum(g[x[i]][x[j]] for i,j,g in terms)
          for x in product(*(range(d) for d in dims))}
    best=min(vals.values())
    W=[x for x,v in vals.items() if v==best]
    def choose(scores):
        rng.shuffle(W)
        return max(W,key=lambda x:sum(row[a] for row,a in zip(scores,x)))
    result=factor(dims,terms,choose)
    rng0,start=rng.getstate(),W[:]
    first=discover(dims,choose)
    rng1=rng.getstate()
    rng.setstate(rng0)
    W[:]=start
    z=discover(dims,choose,batched=True)
    rng.setstate(rng1)
    assert first.blocks==z.blocks and first.calls-first.pair_calls==z.calls-z.pair_calls
    C.update(old=first.calls,better=z.calls<first.calls,worse=z.calls>first.calls)
    assert z.blocks==result.blocks
    r=z.rank
    C.update(insertion=z.insertion_calls,prefix=z.prefix_calls,pair=z.pair_calls,total=z.calls)
    assert result.calls<=2*result.rank+3
    assert result.rank<=sum(dims)-n
    for part in cache[n]:
        cardinality=prod(len({tuple(x[i] for i in b) for x in W}) for b in part)
        coarser=all(any(set(a)<=set(b) for b in part) for a in result.blocks)
        assert (cardinality==len(W))==coarser
    C.update(instances=1,profiles=len(vals),ties=len(W)>1,partitions=len(cache[n]),calls=result.calls,
             mixed=result.affine!=result.blocks,affine=len(result.affine)<n)
print(C)
