from math import comb
from itertools import product
def bound(u,q,h):return sum(min(h,comb(u+i-1,u-1)) for i in range(1,q+1)) if u else 0
steps=0
def build(u,q,h,start=0,cap=None):
    if not min(u,q):return []
    top=min(h,comb(u+q-1,u-1))
    n=bound(u,q,h)
    if cap is not None:n=min(n,cap)
    if not n:return []
    first=min(top,n)
    return build(u-1,q,h,start,first-1)+[(start,start+first)]+build(u,q-1,h,start+first,n-first)
for u,q,h in product(range(1,7),range(1,7),range(1,20)):
    arcs=build(u,q,h)
    n=len(arcs)
    assert n==bound(u,q,h)
    count=[0]*n
    depth=[0]
    for i,(a,b) in enumerate(arcs,1):
        assert b==i and b-a<=h
        depth.append(depth[a]+1)
        for j in range(a,b):count[j]+=1
    steps+=n+sum(count)
    assert steps<300000
    assert max(count)<=u and max(depth)<=q
    tips=[]
    while n:tips.append(n);n=arcs[n-1][0]
    assert len(tips)==q
    for a,b in arcs:
        assert sum(a<j<=b for j in tips)<=1
for u,q in ((2,3),(3,3),(4,4),(5,5)):
    n=comb(u+q,u)-1
    h=comb(u+q-1,u-1)
    print('u q n max parallel rounds ceiling',u,q,n,q,h,(n+q-1)//q)
print('units',steps)
