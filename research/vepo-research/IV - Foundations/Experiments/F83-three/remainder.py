from math import log2,ceil,comb
from random import Random
from itertools import combinations
charged=0
def charge(n):
    global charged
    assert charged+n<=60000
    charged+=n
def code(k):
    b=ceil(k/log2(k))
    # successive cyclic edge distances, k < b(b-1)/2
    pairs=[]
    for d in range(1,(b+1)//2):
        for i in range(b):
            pairs.append(tuple(sorted((i,(i+d)%b))))
            if len(pairs)==k:return b,pairs
    raise AssertionError
rng=Random(83)
for K in (16,32,64,128,256,512,1024):
    L=log2(K)
    for n in range(2,10):
        for _ in range(7):
            charge(n+(1<<n))
            w=[rng.randrange(1,100) for i in range(n)]
            q=[v/sum(w) for v in w]
            b=[rng.choice((rng.randrange(K+1),rng.randrange(K//8+1),0)) for i in range(n)]
            M=max(sum(q[i] for i in range(n) if 1<<i & mask) for mask in range(1<<n)
                  if sum(b[i] for i in range(n) if 1<<i & mask)<=K//8)
            dense=sum(p for p,v in zip(q,b) if v<=K//8 and p>16*M*v/K)
            assert dense<=2*M+1e-12
            h=sum(-p*log2(p) for p in q)
            lower=max(K*max(q), h+L+L*sum(v*p/K for p,v in zip(q,b))/16+K*M/2)
            assert lower>=2*L+log2(L)-14
print("knapsack",charged)

charge(256)
b,pairs=code(128)
deg=[sum(i in pair for pair in pairs) for i in range(b)]
for n in range(4):
    charge(comb(b,n))
    for chosen in combinations(range(b),n):
        patterns={tuple(i in pair for i in chosen) for pair in pairs}
        assert len(patterns)<=1+sum(deg[i] for i in chosen)
print("patterns",charged)
