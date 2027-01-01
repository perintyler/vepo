from itertools import product,combinations
from tomography import reconstruct
from random import Random
from collections import Counter
rng=Random(137)
C=Counter()
for n in range(5):
    pairs=list(combinations(range(n),2))
    for weights in product(range(3),repeat=len(pairs)):
        edges=[(*e,w) for e,w in zip(pairs,weights) if w]
        rows=[[rng.randrange(-10,11) for _ in range(3)] for i in range(n)]
        base=rng.randrange(-5,6)
        def direct(x):
            if any(x[i]>x[j] for i,j,w in edges):return None
            return base+sum(c[t] for c,t in zip(rows,x))+sum(w for i,j,w in edges if x[i]<x[j])
        asked=set()
        def quote(a,b):
            assert 0<=a<=b<=n and (a,b) not in asked
            asked.add((a,b))
            return direct([0]*a+[1]*(b-a)+[2]*(n-b))
        z=reconstruct(n,quote)
        assert z.edges==tuple(edges)
        assert z.queries==len(asked)
        for x in product(range(3),repeat=n):
            assert z.price(x)==direct(x)
        C.update(models=1,queries=z.queries,profiles=3**n)
print(C)
