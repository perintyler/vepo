from signed380 import *
from random import Random
import io,contextlib
r=Random(380); n=0
for j in range(100):
    V=set(range(1,7+j%4))
    Q={1,2,max(V)}
    C=[tuple(sorted(x*r.choice([-1,1]) for x in r.sample(sorted(V-{max(V)}),r.randint(4,len(V)-1))))for i in range(j%17)]
    if j==1:C=[(1,2,3,4),(-2,),(-3,),(-4,)]
    with contextlib.redirect_stdout(io.StringIO()):M=project(V,C,Q,{():2},Work())
    N=Counter()
    for vals in product([0,1],repeat=len(V)):
        n+=1
        X={i for i,b in zip(sorted(V),vals)if b}
        if valid(X,C):N[frozenset(X&Q)]+=1
    assert M==N
print(100,n)
