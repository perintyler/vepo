from vector387 import *
from random import Random
import io,contextlib
r=Random(387);total=0
# Force a,b,c by paired binary rows so the long clause remains after initial units.
V=set(range(1,8));Q={1,2}
R=[(-2,3,4,5)]+[(-v,s) for v in [3,4,5] for s in [6,-6]]+[(-6,3)]
with contextlib.redirect_stdout(io.StringIO()):M=project(V,R,Q,{},Work())
assert M=={frozenset():2,frozenset({1}):2}
print('Sol',len(M),sum(M.values()))
for j in range(80):
    V=set(range(1,7+j%5))
    Q=set(r.sample(sorted(V),r.randint(0,len(V))))
    R=[tuple(sorted(x*r.choice([-1,1])for x in r.sample(sorted(V),r.randint(2,len(V)))))for _ in range(j%15)]
    with contextlib.redirect_stdout(io.StringIO()):M=project(V,R,Q,{():1},Work())
    oracle=Counter()
    for bits in product([0,1],repeat=len(V)):
        X={i for i,z in zip(sorted(V),bits)if z};total+=1
        if valid(X,R):oracle[frozenset(X&Q)]+=1
    assert M==oracle and oracle.keys()<=possible(R,Q,Work())
print('matched',80,total)
