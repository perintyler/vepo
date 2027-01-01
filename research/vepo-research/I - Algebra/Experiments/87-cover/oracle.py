from suite import equality_suite
from collections import Counter
from itertools import product,combinations,count
from random import Random
rng=Random(870)
C=Counter()
def check(p,q,k):
    cursor=count()
    def build(p):return [((None if len(g)==1 else g[0]),[list(next(cursor) for i in range(d)) for d in (g if len(g)==1 else g[1:])]) for g in p]
    a,b=build(p),build(q)
    n=next(cursor)
    def emit(t,s):return [v for i,w in t for v in w[int(i in s)]]
    allm=[frozenset(i for i in range(k) if m>>i&1) for m in range(1<<k)]
    def part(suite):
        labels=list(range(n))
        for s in suite:
            x,y=emit(a,s),emit(b,s)
            if len(x)!=len(y):return None
            for i,j in zip(x,y):
                lo,hi=sorted((labels[i],labels[j]))
                if lo!=hi:labels=[lo if t==hi else t for t in labels]
        return labels
    opt=part(allm)
    suite=equality_suite(p,q,work=C)
    assert len(suite)<=1+sum(len(g)==3 for g in p+q)
    assert part(suite)==opt,(p,q,suite,opt,part(suite))
    assert all(part([s for s in suite if s!=t])!=opt for t in suite)
    C.update(cases=1,feasible=opt!=None,queries=len(suite),full=len(allm),needed=len(suite)>2)
    return len(suite)
S=[(1,)]+[(i,x,y) for i in range(2) for x,y in [(0,1),(1,0),(1,1)]]
plans=[list(row) for j in range(3) for row in product(S,repeat=j)]
for p,q in product(plans,repeat=2):check(p,q,2)
for _ in range(2500):
    k=rng.randint(1,5)
    p=[(rng.randrange(k),rng.randint(0,3),rng.randint(0,3)) for _ in range(rng.randint(1,8))]
    q=rng.sample(p,len(p))
    check(p,q,k)
print(C)
E=list(combinations(range(4),2))
D=Counter()
for m in range(64):
    edges=[e for j,e in enumerate(E) if m>>j&1]
    if not edges:continue
    chrom=min(c for c in range(1,5) if any(all(z[i]!=z[j] for i,j in edges) for z in product(range(c),repeat=4)))
    best=min(t for t in range(3,5) if any(all(len({(x>>i&1,x>>j&1) for x in probes})>=3 for i,j in edges) for probes in combinations(range(16),t)))
    assert best==1+chrom.bit_length()
    q=check([(i,1,1) for i,j in edges],[(j,1,1) for i,j in edges],4)
    D[best,q]+=1
print(D)
