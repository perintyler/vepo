from median538 import *
from itertools import product
from random import Random
rng=Random(538)
seen=0
w=Work()
for _ in range(500):
    n=rng.randint(2,8)
    C=[tuple(rng.choice([-1,1])*i for i in rng.sample(range(1,n+1),rng.randint(1,min(n,4)))) for _ in range(rng.randrange(15))]
    X=[x for x in product([False,True],repeat=n) if all(any(x[abs(i)-1]==(i>0) for i in r) for r in C)]
    if not X:continue
    M={i:sum(x[i-1] for x in X) for i in range(1,n+1)}
    N=len(X)
    base=sum(min(k,N-k) for k in M.values())
    v,Q=certificate(N,M,C,set())
    losses=[sum(N-k if x[i-1] else k for i,k in M.items()) for x in X]
    assert min(losses)>=base+v
    if min(losses)==base+v and all(len(q)==1 for q in Q):
        b,t,count,x,_=solve(N,M,[((),(),C,())],set(),w)
        assert (b+t,count)==(min(losses),losses.count(min(losses)))
        seen+=1
C=[(1,2,3),(-1,-2),(-2,-3),(-1,-3)]
assert certificate(3,{1:1,2:1,3:1},C,set())==(1,[(1,2,3)])
print(seen,dict(w))
