from guard274 import *
from random import Random
r=Random(274)
w=Work()
def check(V,R):
    E=neighbors(V,w)
    roots,miss=sinks(E,R,w,True)
    A=sum(1<<i for i in roots)
    for m in range(16):
        X=sum(1<<i for i,v in enumerate(R)if not v&~m)
        assert reach(E,A,X,w)==X
        assert (reach(E,X&-X,X,w)==X)==(not (A&X&~reach(E,X&-X,X,w)))
    for i in roots:
        X=sum(1<<j for j,v in enumerate(R)if not v&~R[i])
        assert reach(E,1<<i,X,w)&A==1<<i
    return len(roots),miss
for _ in range(200):
    V=[x for x in product(range(2),repeat=4)if r.randrange(3)]or [(0,)*4]
    print('',end='')
    check(V,[0]+[r.randrange(16)for x in V[1:]])
print(check([(0,0),(1,1)],[0,1]))
print(check(list(product(range(2),repeat=5)),[0]*32))
print(200,w)
