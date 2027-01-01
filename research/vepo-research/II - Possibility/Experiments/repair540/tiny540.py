from repair540 import *
from random import Random
rng=Random(540)
w=Work()
ok=0
for j in range(1000):
    n=rng.randint(1,9)
    C=[tuple(rng.choice([-1,1])*i for i in rng.sample(range(1,n+1),rng.randint(1,min(4,n)))) for _ in range(rng.randint(0,16))]
    N=6
    M={i:rng.randint(0,N) for i in range(1,n+1)}
    v,count,x=search(N,M,C,w)
    costs=[]
    for bits in product([False,True],repeat=n):
        y=dict(zip(M,bits))
        if all(satisfies(c,y) for c in C):
            costs.append(sum((N-k if y[i] else k)-min(k,N-k) for i,k in M.items()))
    if costs:
        assert (v,count)==(min(costs),costs.count(min(costs)))
        ok+=1
    else:assert count==0 and x is None
print(ok,dict(w))
