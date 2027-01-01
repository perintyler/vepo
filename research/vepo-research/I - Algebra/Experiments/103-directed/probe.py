from footprints import Footprints
from collections import Counter
from itertools import combinations, product
from random import Random
C=Counter()
def check(r,h):
    n=len(r)
    g=Footprints(r,h,2)
    if len(set().union(*h))<n:return
    for s in product(range(3),repeat=n):
        f={i for i,v in enumerate(s) if v==1}
        u={i for i,v in enumerate(s) if v==2}
        res=True
        for rank in sorted(set(r)):
            low={i for i,v in enumerate(r) if v<=rank}
            adj={i:set() for i in low}
            for a,b in h:
                if a in low and b in low:
                    adj[a].add(b)
                    adj[b].add(a)
            iso=sum(not adj[i] for i in low&f)
            L={frozenset((i,j)) for i in low&f if len(adj[i])==1 for j in adj[i] if r[i]<=r[j]}
            w=set().union(*L)
            if len((u&low)|w)>2*len(L)+iso:
                res=False
                break
        actual=g.viable(f,u)
        C['states']+=1
        if res!=actual:
            tag='miss' if actual else 'false'
            if not C[tag]:print(tag,r,h,s,f,u,flush=True)
            C[tag]+=1
            assert len(u)>1
    C['graphs']+=1
for n in range(2,6):
    edges=list(combinations(range(n),2))
    for m in range(1<<len(edges)):
        h=[e for j,e in enumerate(edges) if m>>j&1]
        for t in range(1<<(n-1)):
            r=[(t%(1<<j)).bit_count() for j in range(n)]
            check(r,h)
        if C['states']>=2200000:break
    print(C,flush=True)
rng=Random(1030)
for j in range(400):
    n=rng.randint(5,7)
    edges=list(combinations(range(n),2))
    check([rng.randrange(4) for _ in range(n)],rng.sample(edges,rng.randint(n//2,len(edges))))
print(C)
