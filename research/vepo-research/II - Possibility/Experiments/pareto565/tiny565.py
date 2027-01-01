from proof565 import *
from random import Random
from contextlib import redirect_stdout
from io import StringIO
rng=Random(565)
count=0
for i in range(500):
    T=[];P=rng.randrange(1,6)
    for j in range(rng.randint(1,6)):
        T.append([(0,0,1,0)]+[(rng.randrange(-6,12),rng.randrange(0,25),1,(k+1)<<(j*2)) for k in range(rng.randrange(1,4))])
    rows=[(sum(x[0] for x in L),sum(x[1]-P*x[0] for x in L)) for L in product(*T)]
    Q=[]
    for L in T:
        A={}
        for h,c,n,y in L:add(A,h,c,n,y,Work())
        Q.append(trim(A,P,500))
    with redirect_stdout(StringIO()):
        ans=budgets(join(Q,P,500,Work(),end=20),500,P,20)
    for b,(h,v,n,y) in enumerate(ans):
        costs=[u for k,u in rows if k<=b]
        assert v==min(costs) and n==costs.count(v)
        count+=1
A=[[(0,0,1,0),(1,1,1,1)]]
assert budgets(join(A,1,1,Work(),end=1),1,1,1)[1][2]==2
print(count)
