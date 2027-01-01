from margin566 import *
from random import Random
rng=Random(566)
stats=Counter()
for i in range(600):
    T=[];P=rng.randrange(1,6)
    for j in range(rng.randint(1,6)):
        choices=[(0,0,1,0)]+[(rng.randrange(-6,12),rng.randrange(0,25),1,(k+1)<<(j*2)) for k in range(rng.randrange(1,4))]
        A={}
        for h,c,n,y in choices:add(A,h,c,n,y,Work())
        T.append(trim(A,P,500))
    rows=[(sum(x[0] for x in L),sum(x[1]-P*x[0] for x in L),prod(x[2] for x in L)) for L in product(*T)]
    Q=merge5(T,P,500,Work(),20,'big')
    for b in range(21):
        h,c,n,y,g=max(row for row in Q if row[0]<=b)
        opt=min(u for d,u,m in rows if d<=b)
        count=sum(m for d,u,m in rows if d<=b and u==opt)
        assert opt==c-P*h and count>=n
        if b-h<g:
            assert count==n
            stats['cert']+=1
        else:stats['missed']+=count>n
A=merge5([[(0,0,1,0),(1,1,1,1)]],1,1,Work(),1,'big')
assert A==[(0,0,1,0,1)]
print(dict(stats))
