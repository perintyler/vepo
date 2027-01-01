from grow332 import *
from random import Random
r=Random(332)
n=0
for j in range(150):
    V=set(range(1,4+j%5))
    L={v:set(r.sample(range(len(V)),1+j%2))for v in V}
    C=[]
    for _ in range(j%14):
        T=r.sample(sorted(V),r.randint(2,len(V)))
        p=r.randint(1,len(T)-1)
        C.append((set(T[:p]),set(T[p:])))
    d={}
    for mask in range(1<<len(V)):
        X=frozenset(i for i in V if mask>>(i-1)&1)
        if any(X&B and not X&A for A,B in C):continue
        d[X]=min((max(files(X-Y,L),v)for Y,v in d.items()if Y<X),default=0)
    z=d[frozenset(V)]
    assert not policy(V,C,L,z,Work())[1]
    assert policy(V,C,L,z-1,Work())[1]
    n+=len(d)
print(150,n)
