from choose import Choices,cheapest
from collections import Counter
from random import Random
from itertools import product,count
rng=Random(959)
C=Counter()
def check(p,q,n,explicit=False):
    prices={i:rng.randint(-3,3) for i in range(n)}
    lo=rng.randrange(n+1)
    hi=rng.randrange(lo,n+1)
    valid=[m for m in range(1<<n) if lo<=m.bit_count()<=hi]
    circ=Choices()
    if explicit:
        valid=rng.choices(valid,k=rng.randint(1,9))
        root=circ.either(*(circ.leaf(range(n),[i for i in prices if m>>i&1]) for m in valid))
    else:root=circ.weight(range(n),lo,hi)
    suite=cheapest(p,q,circ,root,prices,work=C)
    cursor=count()
    def slots(plan):
        return [(g[0],[tuple(next(cursor) for _ in range(d)) for d in (g if len(g)==1 else g[1:])]) for g in plan]
    x,y=slots(p),slots(q)
    N=next(cursor)
    def emit(t,s):
        return [i for g,v in t for i in v[int(len(v)>1 and g in s)]]
    def key(m):
        return sum(prices[i] for i in prices if m>>i&1),m
    labels=list(range(N))
    expected=[]
    prefix=[]
    for cost,m in sorted(map(key,set(valid))):
        s=frozenset(i for i in prices if m>>i&1)
        a,b=emit(x,s),emit(y,s)
        if len(a)!=len(b):
            expected.append((cost,s))
            break
        first=next((i for i,j in zip(a,b) if labels[i]!=labels[j]),None)
        if first is not None:
            expected.append((cost,s))
            bits=[v==labels[first] for v in labels]
            def match(u,v):return list(map(bits.__getitem__,u))==list(map(bits.__getitem__,v))
            assert all(match(u,v) for u,v in prefix) and not match(a,b)
            C['witnesses']+=1
        prefix.append((a,b))
        for i,j in zip(a,b):
            u,v=labels[i],labels[j]
            if u!=v:labels=[u if t==v else t for t in labels]
    assert tuple(expected)==suite,(p,q,valid,prices,expected,suite)
    C.update(cases=1,probes=len(suite),exhaustive=len(set(valid)),nontrivial=len(suite)>1)
A=[(0,1,0),(0,0,1),(1,1,1),(1,0,1),(1,1,0),(1,)]
for p,q in product(list(product(A,repeat=2)),repeat=2):check(p,q,2)
print(C)
for _ in range(3800):
    n=rng.randint(1,6)
    p=[(rng.randrange(n),rng.randint(0,3),rng.randint(0,3)) for i in range(rng.randint(1,7))]
    q=rng.sample(p,len(p))
    if rng.randrange(5)==0:q.append((rng.randrange(n),0,1))
    check(p,q,n,rng.randrange(3)==0)
print(C)
