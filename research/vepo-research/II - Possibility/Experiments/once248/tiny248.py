from once248 import *
from random import Random
rng=Random(248)
w=Work()
def brute(X,Y,B):
    L=[i for i,(x,y)in enumerate(zip(X,Y))if x!=y]
    F=1<<len(L)
    D=[100]*F
    D[0]=0
    for m in range(1,F):
        x=list(X)
        for h in indices(m):x[L[h]]=Y[L[h]]
        if violation(x,B):continue
        b=m
        while b:
            D[m]=min(D[m],max(b.bit_count(),D[m^b]))
            b=m&(b-1)
            w.charge('masks',1)
    return D[-1]
tested=loose=0
for _ in range(70):
    n=rng.randint(2,4)
    k=rng.randint(2,3)
    D=[list(range(k))]*n
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(n),2)for a,b in product(range(k),repeat=2)if not rng.randrange(4)]
    S,A=make(D,B)
    upper=bounds(envelope(S,S,A,w))[0][0]
    good=[x for x in product(range(k),repeat=n)if not violation(x,B)]
    tight=0
    for x,y in combinations(good,2):
        steps=route(x,y,A)
        z=size(steps)
        assert z==brute(x,y,B)<=upper and all(not violation(q,B)for q in one(x,y,steps))
        tight=max(tight,z)
        tested+=1
    loose+=upper>max(1,tight)
print(tested,loose,w)
