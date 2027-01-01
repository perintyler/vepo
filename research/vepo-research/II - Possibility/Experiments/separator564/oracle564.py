from carry564 import *
from random import Random
rng=Random(564)
w=Work()
for k in range(400):
    n=rng.randrange(1,11)
    V=set(range(1,n+1))
    x={j:rng.choice([False,True]) for j in V}
    def row(b):
        return tuple(j*rng.choice([-1,1]) for j in rng.sample(sorted(V),rng.randint(1,min(n,b))))
    C=[row(4) for i in range(rng.randrange(15))]
    T=[(row(2),rng.choice([False,True]),rng.randint(-5,7),rng.randint(-8,8)) for _ in range(rng.randint(1,14))]
    A=solve(V,C,T,x,w)
    B={}
    for vals in product([False,True],repeat=len(V)):
        a=dict(zip(V,vals))
        if not all(satisfies(c,a) for c in C):continue
        h=v=0
        y=sum(1<<j for j in V if x[j]!=a[j])
        for lits,b,s,t in T:
            if all(a[abs(i)]==(i>0) for i in lits)!=b:h+=s;v+=t
        B.setdefault(h,[]).append((v,y))
    assert set(A)==set(B)
    for h,rows in B.items():
        cost,mask=min(rows)
        assert A[h]==(cost,sum(c==cost for c,y in rows),mask)
print(dict(w))
