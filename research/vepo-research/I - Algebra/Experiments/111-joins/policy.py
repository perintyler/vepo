from joins import Universe,Ranked
from itertools import combinations
from collections import Counter
from random import Random
rng=Random(111)
C=Counter()
for n in range(1,6):
    g=Universe(n)
    for levels in ([[tuple(0 for _ in range(n))]] if n==1 else [[tuple(max(0,i-j) for i in range(n)) for j in range(1,n)]]):
        a=Ranked(g,levels)
        obs=lambda w:next((j for j,p in enumerate(levels) if any(w[i]!=w[k] and p[i]==p[k] for i,k in g.pairs)),None)
        for belief,q in a.cost.items():
            worst=0
            for i,w in enumerate(g.worlds):
                if not belief>>i&1:continue
                before=a.work['queries']
                b,answer=a.repair(belief,lambda x,y:w[x]==w[y])
                worst=max(worst,a.work['queries']-before)
                assert not a.cost[b] and b>>i&1 and answer==obs(w)
                C.update(decisions=1)
            assert worst==q
            C.update(states=1)
        raw=list(range(n))
        b,_=a.repair(g.full,lambda i,j:raw[i]==raw[j])
        for _ in range(500):
            i=rng.randrange(n)
            raw[i]=rng.randrange(3)
            t=g.reset[b][i]
            assert a.cost[t]<=2
            b,value=a.repair(t,lambda i,j:raw[i]==raw[j])
            assert value==obs(raw)
            C.update(steps=1)
print(C)
