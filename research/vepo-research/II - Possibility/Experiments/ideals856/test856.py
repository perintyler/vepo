from ideals856 import *
from itertools import product
from random import Random
from collections import Counter
rng=Random(856)
for n in range(2,8):
    A=dict.fromkeys(range(1,n+1),False)
    C=dict.fromkeys(A,True)
    steps=[[i] for i in A]
    for j in range(35):
        H={c for c in [tuple(rng.choice([1,-1])*rng.choice(list(A)) for i in range(3)) for k in range(n*2)] if all(valid(toggle(A,set(range(1,m+1))),[c]) for m in range(n+1))}
        w=Budget()
        ideal,static,arcs=project(A,C,H,steps,w)
        result={}
        pair(A,C,H,steps,w,result)
        for key,rows in [('ideal',ideal),('static',static)]:
            count=Counter()
            for s in product([False,True],repeat=n):
                z=dict(zip(A,s))
                if valid(z,rows):
                    count[sum(s)]+=1
                    assert valid(z,H)
                    if key=='ideal':verify(A,C,H,sorted(steps,key=lambda g:not z[g[0]]),w)
            assert count==result[key]
A=dict.fromkeys([1,2,3],False)
C=dict.fromkeys(A,True)
r={}
pair(A,C,{(1,2,-3)},[[1],[2],[3]],Budget(),r)
assert r['ideal'][2]==2 and r['static'][2]==3
print('211 controls checked')
