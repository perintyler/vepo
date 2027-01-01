from broadcast521 import *
from random import Random
from itertools import combinations
rng=Random(521)
def brute(R,sz):
    tables=list(product(*map(range,sz)))
    return next(k for k in range(1,len(tables)+1) if any(all(any(covers(t,r) for t in T) for r in R) for T in combinations(tables,k)))
assert brute([(3,),(5,),(6,)],[3])==2
for _ in range(200):
    n=rng.randint(1,6)
    G=[]
    dims=[]
    for i in range(rng.randint(1,2)):
        dims.append(rng.randint(2,3))
        C=[(x,0) for x in range(1<<n) if rng.randrange(2)]
        F=[[rng.randint(-2,2) for _ in range(n+1)] for _ in range(dims[-1])]
        G.append((i,1,C,[0,*bits((1<<n)-1)],F))
    w=Work()
    R=set(rows((1<<n)-1,G,w))
    assert R=={check(x,G) for x in range(1<<n)}
    assert brute(R,dims)==brute(minimal(R,w),dims)
print('200 exhaustive + pairwise trap')
