from both531 import *
from itertools import product
from random import Random
rng=Random(531)
total=0
w=Work()
for trial in range(400):
    n=rng.randrange(1,9)
    V=list(range(1,n+1))
    C=[tuple(j*rng.choice([-1,1]) for j in rng.sample(V,rng.randint(1,min(n,4)))) for _ in range(rng.randrange(15))]
    parent=[(rng.randrange(i),rng.randrange(2)) if i else None for i in range(n)]
    signs={j for r in C for j in r}
    proj=set()
    lower=upper=flips=0
    seen=set()
    for X in product([0,1],repeat=n):
        if not all(any(X[abs(j)-1]==(j>0) for j in r) for r in C):continue
        seen.add(X)
    for X in seen:
        obs={0}
        for i,(j,b) in enumerate(parent[1:],1):
            if j in obs and X[j]==b:obs.add(i)
        hidden=set(range(n))-obs
        proj.add(tuple((i,X[i]) for i in sorted(obs)))
        upper+=all(X[i]==(i+1 in signs or -(i+1) not in signs) for i in hidden if i+1 not in signs or -(i+1) not in signs)
        lower+=not hidden
        d=sum(X[:i]+(1-X[i],)+X[i+1:] in seen for i in hidden)
        flips+=1<<(n-d)
    assert lower<=len(proj)<=upper and len(proj)<<n<=flips
    z=reduce(C,(),w)
    if z is None:assert not seen
    else:
        fixed,R=z
        U=set(V)-fixed
        order,_=min_fill(graph(U,R),w)
        assert compile_index(U,R,order,w)[0]==len(seen)
    total+=len(proj)
print(total,dict(w))
