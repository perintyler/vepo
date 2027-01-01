from footprints import Footprints
from collections import Counter
from itertools import product,combinations
from random import Random
rng=Random(1000)
C=Counter()
def test(n,edges,rg):
    g=Footprints(rg,edges,2)
    def ok(s,end):
        adj={i:set() for i in range(end)}
        touched=set()
        for e in edges:
            p=[v for v in e if v<end]
            touched.update(p)
            if len(p)==2:
                i,j=p
                adj[i].add(j)
                adj[j].add(i)
        f={i for i in range(end) if s[i]==1}
        u={i for i in range(end) if s[i]==2}
        if f-touched:return True
        forced={frozenset([i,*adj[i]]) for i in f if len(adj[i])<=1}
        return len(u.union(*forced))<=2*len(forced)
    for s in product(range(3),repeat=n):
        f=[i for i,x in enumerate(s) if x==1]
        u=[i for i,x in enumerate(s) if x==2]
        v=g.viable(f,u)
        w=all(ok(s,k) for k in range(1,n+1) if k==n or rg[k-1]!=rg[k])
        C['cases']+=1
        if v!=w:
            if not C['errors']:print(n,edges,rg,s,v,w,flush=True)
            C['errors']+=1
            if len(set(rg))==1:raise AssertionError()
    C['graphs']+=1
for n in range(1,6):
    E=list(combinations(range(n),2))
    for mask in range(1<<len(E)):test(n,[e for j,e in enumerate(E) if mask>>j&1],[0]*n)
    print(C,flush=True)
for n in range(2,5):
    E=list(combinations(range(n),2))
    for mask in range(1<<len(E)):
        for m in range(1<<(n-1)):
            test(n,[e for j,e in enumerate(E) if mask>>j&1],[(m%(1<<j)).bit_count() for j in range(n)])
print(C,flush=True)
for _ in range(330):
    n=rng.randint(4,7)
    E=list(combinations(range(n),2))+[(j,) for j in range(n)]
    test(n,rng.sample(E,rng.randint(1,len(E))),sorted(rng.randrange(4) for _ in range(n)))
print(C)
