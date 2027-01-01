from energy542 import *
from random import Random
from itertools import combinations
rng=Random(542)
w=Work()
ok=0
tot=0
for j in range(320):
    n=rng.randint(2,7)
    C=[tuple(rng.choice([-1,1])*i for i in rng.sample(range(1,n+1),rng.randint(1,min(n,4)))) for _ in range(rng.randint(0,11))]
    X=[dict(enumerate(bits,1)) for bits in product([False,True],repeat=n)]
    X=[x for x in X if all(satisfies(c,x) for c in C)]
    if not X:continue
    N=len(X)
    M={i:sum(x[i] for x in X) for i in X[0]}
    D={(a,b):sum(x[a] and x[b] for x in X) for a,b in combinations(M,2)}
    L=[s*i for i in [*M,TRUE] for s in [1,-1]]
    F=[]
    for k in range(rng.randint(0,20)):
        r,g=rng.choices(L,k=2)
        v=frequency(N,M,D,r,g)
        assert v==sum(bit(x,r) and bit(x,g) for x in X)
        F.append(('p',k,r,g,rng.randint(1,100),v))
    costs=[objective(F,N,x) for x in X]
    for af in [True,False]:
        E=reduce_cost(N,M,D,F,af)
        assert all(reduced_score(E,x)==v for x,v in zip(X,costs))
        v,count,x=optimize(C,E,w)
        assert (v,count)==(min(costs),costs.count(min(costs))) and x in X
    ok+=1
    tot+=N
print('checked',ok,tot,dict(w))
