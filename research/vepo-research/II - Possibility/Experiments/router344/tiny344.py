from router344 import *
from random import Random
from itertools import combinations
rng=Random(344);n=0
for j in range(300):
    V=set(range(1,4+j%5));L={i:{2*i,2*i+1}for i in V}
    C=[]
    for _ in range(j%12):
        g=rng.sample(sorted(V),rng.randint(2,len(V)))
        k=rng.randint(1,len(g)-1)
        C.append([-i for i in g[:k]]+g[k:])
    T=[set(row)for k in range(1,5)for row in combinations(sorted(V),k)]
    masks=mask_table(V,T)
    good=[{i for i in V if m>>(i-1)&1}for m in range(1<<len(V))]
    good=[s for s in good if all(any((abs(x)in s)==(x>0)for x in c)for c in C)]
    X,Y=rng.sample(good,2)
    D,R=project(X,Y,C,Work())
    ban=0
    for A,B in R:ban|=block(A,B,masks)
    for i,t in enumerate(T):
        assert ((X^(t&D))in good)==(not (ban>>i)&1)
        n+=1
    try:P=splice(D,R,L,T,masks,Work())
    except ValueError:continue
    verifyroute(D,R,P,L)
    for row in P:
        X=X^row
        assert X in good
    assert X==Y
print('tests',n)
