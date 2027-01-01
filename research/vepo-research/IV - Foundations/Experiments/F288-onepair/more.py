from itertools import combinations,product
from collections import defaultdict
cost=0
def tick(n=1):
    global cost
    assert cost+n<=540000
    cost+=n
def cases(m,n,w):
    by=defaultdict(list)
    def dense(z):
        if len(z)==n:
            yield z
            return
        for i in range(m):
            y=z+(i,)
            if len(y)<w or len(set(y[-w:]))==m:
                yield from dense(y)
    for z in dense(()):
        tick()
        if any(len(set(z[t:t+w]))!=m for t in range(n+1-w)):continue
        shape=tuple(z.count(i) for i in range(m))
        if shape==tuple(sorted(shape,reverse=True)):by[shape].append(z)
    for shape,words in by.items():
        labels=[(i,k) for i in range(m) for k in range(1,shape[i]+1)]
        edges=[(x,y) for x in labels for y in labels if x[0]!=y[0]]
        masks=defaultdict(int)
        trio=defaultdict(int)
        for z in words:
            tick()
            visits=[(i,z[:j+1].count(i)) for j,i in enumerate(z)]
            order={v:i for i,v in enumerate(visits)}
            E=sum(1<<k for k,(x,y) in enumerate(edges) if 1<=order[y]-order[x]<=w)
            pins=[tuple(z[:j].count(i) for i in range(m)) for j in range(1,n)]
            for p,q in combinations(pins,2):masks[p,q]|=E
            for t in combinations(pins,3):trio[t]|=E
        right=defaultdict(list)
        for p,q in masks:right[p].append(q)
        # F285 ensures every candidate triple occurs without the edge.
        for p,q in masks:
            for r in right[q]:
                tick()
                a=masks.get((p,r),0)
                if not a:continue
                assert (p,q,r) in trio
                bad=masks[p,q]&masks[q,r]&a&~trio[p,q,r]
                if bad:
                    return shape,edges[bad.bit_length()-1],(p,q,r)
for m,n,w in [(3,11,4),(3,12,4),(3,11,5),(4,9,5),(4,10,5),(5,9,6)]:
    if cost>320000:break
    got=cases(m,n,w)
    print(m,n,w,cost,got,flush=True)
    if got:break
