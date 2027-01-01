from geodesic258 import *
from random import Random
rng=Random(258)
w=Work()
def directed(i,a,b):return (b-a)%4*(i+1)
def oracle(good,X,b,dist):
    todo=[(0,X)]
    best={}
    while todo:
        d,x=heappop(todo)
        if x in best:continue
        best[x]=d
        for y in good:
            if y not in best and hamming(x,y)<=b:
                heappush(todo,(d+sum(dist(i,a,c)for i,(a,c)in enumerate(zip(x,y))),y))
    return best
count=0;eligible=0
for _ in range(30):
    L,R=(3,1,7,7),(12,2,7,7)
    B=[((0,3),(1,2)),((0,12),(1,1))]
    B+=[((i,1<<a),(j,1<<b))for i,j in [(0,2),(0,3),(1,2),(1,3),(2,3)]
       for a in indices(L[i]|R[i])for b in indices(L[j]|R[j])if b!=0 and a!=0 and not rng.randrange(4)]
    _,A=make([range(4)]*4,B)
    try:model=build(L,R,A,w)
    except AssertionError:continue
    eligible+=1
    U,V=([x for x in product(*map(indices,Q))if not violation(x,B)]for Q in [L,R])
    for dist in [unit,directed]:
        for x in U:
            D=oracle(U+V,x,2,dist)
            for y in V:
                d,n,moves=shortest(model,A,x,y,w,dist)
                replay(x,y,B,2,moves,lambda x:True)
                assert D[y]==d
                count+=1
print(count,eligible,w)
