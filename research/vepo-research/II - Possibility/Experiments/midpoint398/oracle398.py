from midpoint398 import *
from random import Random
r=Random(398);w=Work();n=0
for j in range(150):
    V=set(range(1,5+j%5))
    a=set();b={1,2,3}
    H=[frozenset(b),frozenset({1,3,4})]
    pools=[V-b];W={v:r.randint(1,3)for v in V}
    R=[(-1,2,4),(-2,3,4),(-3,1,4)]
    for _ in range(j%10):
        c=tuple(i*r.choice([-1,1])for i in r.sample(sorted(V),3))
        if valid(a,[c])and valid(b,[c]):R.append(c)
    A,F=formula(V,R,H,W,a,b,pools,w)
    Q=dpll(A,F,b,w)
    feasible=False
    for s in product([0,1],repeat=len(V)):
        n+=1
        X={i for i,z in zip(sorted(V),s)if z}
        if valid(X,R) and not any(h<=(X^t)for h in H for t in (a,b)):
            if len(X-b)==1 and sum(W[i]for i in X-b)==min(W[i]for i in V-b):feasible=True
    assert feasible==(Q is not None)
    if feasible:assert valid(Q,F)
print("oracle",n,w)
