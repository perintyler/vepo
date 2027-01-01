from route389 import *
from itertools import product
from collections import deque
def states(V,R):return [{v for v,b in zip(sorted(V),bits)if b}for bits in product([0,1],repeat=len(V))if valid({v for v,b in zip(sorted(V),bits)if b},R)]
assert program([(-1,2),(1,-2,3,4)],1,2,Work())is None
n=0
for k in range(1,5):
    V=set(range(1,k+5))
    R=[(-1,2),(1,-3,4)]+[(1,-2,v)for v in range(5,k+5)]
    L={v:{v}for v in V};L[2].add(20)
    P=program(R,1,2,Work())
    F=states(V,R)
    for a in F:
        if 2 in a:continue
        for b in F:
            if 1 not in b:continue
            z,missing=bridge(P,a,b)
            assert valid(z,R)and 2 in z and 1 not in z
            assert (z^a)&(z^b)==missing
            assert (apply(P,a,b)is None)==bool(missing)
            for x,y in [(a,z),(z,b)]:
                reachable=[x]
                for t in reachable:
                    if t==y:break
                    reachable.extend(s for s in F if s not in reachable and s^t<=y^t and files(s^t,L)<=2)
                assert y in reachable
            n+=1
print("matched",n)
