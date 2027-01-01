from support import *
from random import Random
r=Random(6201)
w=Counter()
for _ in range(140):
    n=r.randint(1,9)
    m=r.randint(1,4)
    menus=[(r.randint(1,4),[]) for i in range(m)]
    for i in range(n): r.choice(menus)[1].append((r.randint(0,3),1<<i))
    for b,ops in menus: ops.sort()
    D=r.randrange(1<<n)
    P=r.randrange(1<<n)&~D
    Q=r.randint(P.bit_count(),n)
    v,e=r.randint(1,140),r.randint(0,6)
    best=99
    def cost(x):
        size=1
        price=0
        for b,row in menus:
            cs=[c for c,k in row if x&k]
            size*=b+len(cs)
            price+=max([0]+cs)
        return (x|P).bit_count() if price<=e and size>=v else 99
    for x in range(1<<n):
        w['masks']+=1
        if not x&D: best=min(best,cost(x))
    picked=completion(P,D,Q,w,menus,v,e)
    assert (picked is None)==(best>Q)
    if picked is not None: assert not picked&D and cost(picked)==best
print(w)
