from fault282 import *
from random import Random
rng=Random(282)
w=Work()
for _ in range(200):
    V=set(range(rng.randint(2,7)))
    E={(i,j):rng.randrange(32)if rng.randrange(2)else 0 for i,j in product(V,repeat=2)if i!=j and not rng.randrange(3)}
    p=rng.randint(1,5)
    S=losses(V,E,0,p,w)
    for m in range(32):
        if m.bit_count()>p:continue
        G=[e for e,x in E.items()if not x or x&~m]
        C=set(next((row for row in parts(V,G)if 0 in row),[0]))
        assert V-C=={i for i,row in S.items()if any(not f&~m for f in row)}
print(200,w)
V=set(range(6))
T={(i,(i+1)%6):1<<i for i in V}
print("cycle",losses(V,T,0,2,w))
print("fixed",losses(V,{e:0 for e in T},0,2,w))
