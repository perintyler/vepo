from random import Random
from sparse443 import *
from itertools import product
r=Random(443)
L=Work()
total=0
for _ in range(100):
    rows={}
    for j in range(r.randint(1,6)):
        h=hull([(0,r.randint(1,50)),(r.randint(1,50),0),(r.randint(1,50),r.randint(1,50))])
        rows[j]=h
    X,Y=r.randint(0,50),r.randint(0,50)
    ans=len(rows)
    for z in product(*(h+Z for h in rows.values())):
        if sum(x for x,y in z)<=X and sum(y for x,y in z)<=Y:
            ans=min(ans,z.count((0,0)))
        total+=1
    assert necessary(rows,X,Y,L)<=ans==enough(rows,X,Y,L)[0]
print(total,dict(L))
h=((0,4),(3,3),(4,0))
assert enough({0:h},3,3,L)[0]==0 and enough({0:hull(h)},3,3,L)[0]==1
