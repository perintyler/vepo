from joins import Universe, Ranked
from itertools import combinations
from collections import Counter
for n in range(2,7):
    u=Universe(n)
    print(n,len(u.states),flush=True)
    if n==6:
        levels=[[0,0,1,2,3,4],[0]*6]
        b=u.facts([],[(i,j) for i in range(2) for j in range(2,6)])
        g=Ranked(u,levels)
        assert max(u.lower(b,p) for p in levels)==1
        print('gap family',g.cost[b],g.work)
        assert g.cost[b]>=2
        break
    goals=[w for w in u.worlds if w==tuple(sorted(w)) and list(Counter(w).values())==sorted(Counter(w).values(),reverse=True)]
    best=None
    tally=Counter()
    for a in goals:
        if u.constraint(a)==u.full:continue
        stages=[a] if max(a)==0 else [a,(0,)*n]
        for gs in [stages[:1],stages]:
            g=Ranked(u,gs)
            for b,v in g.cost.items():
                d=max(u.lower(b,p) for p in gs)
                assert d<=v
                tally[v-d]+=1
                if not d and v:
                    pos=[p for p in u.pairs if b&u.yes[p]==b]
                    neg=[p for p in u.pairs if not b&u.yes[p]]
                    key=(len(pos)+len(neg),pos,neg,gs,v)
                    if not best or key<best:best=key
    print('templates',n,best,tally,flush=True)
