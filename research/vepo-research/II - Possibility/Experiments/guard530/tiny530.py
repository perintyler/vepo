from guard530 import *
from random import Random
from itertools import product
rng=Random(530)
w=Work()
def test(O,C):
    f=project(O,C,w)
    def sat(X):return all(any(X[abs(i)]==(i>0) for i in r) for r in C)
    H={abs(i) for r in C for i in r}-O
    for values in product([False,True],repeat=len(O)):
        y=dict(zip(sorted(O),values))
        x=f.fill(y)
        ok=any(sat({**y,**dict(zip(sorted(H),u))}) for u in product([False,True],repeat=len(H)))
        assert (x is not None)==ok
        if ok:assert sat(x) and all(x[i]==v for i,v in y.items())
test({1,2},[(1,3),(2,3),(-3,)])
for _ in range(400):
    V=list(range(1,rng.randint(2,9)))
    C=[tuple(x*rng.choice([-1,1]) for x in rng.sample(V,rng.randint(1,min(4,len(V))))) for i in range(rng.randint(1,20))]
    test(set(rng.sample(V,rng.randint(0,len(V)))),C)
print(dict(w))
# Distinct output clauses can multiply even with just one hidden pivot.
n=100
O=set(range(1,2*n+1))
C=[(i,2*n+1) for i in range(1,n+1)]+[(i,-2*n-1) for i in range(n+1,2*n+1)]
z=Work()
f=project(O,C,z)
print(len(f.gates),len(f.rules),dict(z))
assert z['resolves']==1
