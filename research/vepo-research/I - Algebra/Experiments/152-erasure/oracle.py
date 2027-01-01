from itertools import combinations,product
from collections import Counter
from random import Random
from cutnet import cuts,quotient,reconstruct,recent
stats=Counter()
for n,limit in [(4,4),(5,2)]:
    pairs=list(combinations(range(n),2))
    for mult in product(range(limit),repeat=len(pairs)):
        edges=[e for e,w in zip(pairs,mult) for i in range(w)]
        for r in [1,2,3]:
            parts,got=reconstruct(n,cuts(n,edges,r),r)
            idx={p:i for i,c in enumerate(parts) for p in c}
            expected=sorted(tuple(sorted([idx[u],idx[v]])) for u,v in edges if idx[u]!=idx[v])
            assert list(got)==expected,(edges,r,parts,got,expected)
            stats['rebuild']+=1
for r in range(4,8):
    n=2*(r-1)
    a=list(product(range(r-1),range(r-1,n)))
    flip=list(range(n))
    flip[0],flip[-1]=flip[-1],flip[0]
    b=[(flip[i],flip[j]) for i,j in a]
    assert cuts(n,a,r)==cuts(n,b,r)
    assert len(quotient(n,cuts(n,a,r),r))==n
    stats['obstruction']+=1
rng=Random(152)
for _ in range(80):
    n=rng.randrange(2,7)
    probes=[(i//3,*rng.sample(range(n),2)) for i in range(24)]
    for r in [1,2,3,4]:
        saved=[]
        for t,u,v in probes:
            saved=recent(n,[(t,u,v)]+saved,r)
        for t in range(8):
            p=recent(n,[e for e in reversed(probes) if e[0]<=t],r)
            assert len(p)<=r*(n-1)
            for a in range(t+1):
                assert cuts(n,[(u,v) for j,u,v in p if j>=a],r)==cuts(n,[(u,v) for j,u,v in probes if a<=j<=t],r)
                stats['suffixes']+=1
        for a in range(8):
            assert cuts(n,[(u,v) for j,u,v in saved if j>=a],r)==cuts(n,[(u,v) for j,u,v in probes if j>=a],r)
print(stats)
