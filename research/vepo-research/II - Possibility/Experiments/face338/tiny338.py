from face338 import *
from random import Random
def check(V,C,L):
    w=Work()
    good=[frozenset(i for i in V if j>>(i-1)&1)for j in range(1<<len(V))]
    good=[r for r in good if all(any((abs(i)in r)==(i>0)for i in c)for c in C)]
    want=got=0
    for X in good:
        d={X:0}
        for Y in sorted(good,key=lambda r:len(X^r)):
            if X==Y:continue
            opt=[max(v,files(Y^Z,L))for Z,v in d.items()if X^Z<=X^Y]
            d[Y]=min(opt)
            got=max(got,d[Y])
            if len(opt)==1:want=max(want,files(X^Y,L))
            a,b,_=bounds(X,Y,C,L,w)
            assert a<=d[Y]<=b
    assert want==got
    return len(good)*(len(good)-1)
rng=Random(338);n=0
for j in range(45):
    V=set(range(1,4+j%5))
    L={i:set(rng.sample(range(7),1+j%2))for i in V}
    C=set()
    for _ in range(j%13):
        seq=rng.sample(sorted(V),rng.randint(2,len(V)))
        k=rng.randint(1,len(seq)-1)
        C.add(tuple([-i for i in seq[:k]]+seq[k:]))
    n+=check(V,C,L)
print(n)
