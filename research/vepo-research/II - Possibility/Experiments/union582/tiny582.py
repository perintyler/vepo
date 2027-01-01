from union582 import *
from random import Random
r=Random(582)
w=Work()
assert fails(obstacles([(1,-2)],{1:True,2:True},{1:1,2:2}),1,w)
assert not fails(obstacles([(1,-2)],{1:True,2:True},{1:1,2:2}),2,w)
for trial in range(150):
    A={j:r.choice([True,False]) for j in range(1,8)}
    F={i:r.randrange(32) for i in A}
    C=[tuple(i*r.choice([1,-1]) for i in r.sample(range(1,8),r.randint(1,5))) for _ in range(6)]
    C=[c for c in C if satisfies(c,A)]
    L=obstacles(C,A,F)
    good=[all(satisfies(c,{i:b^bool(F[i]&T) for i,b in A.items()}) for c in C) for T in range(32)]
    for S in range(32):
        assert fails(L,S,w)==any(not good[T] for T in range(32) if T&S==T)
print('cases',4800,dict(w))
