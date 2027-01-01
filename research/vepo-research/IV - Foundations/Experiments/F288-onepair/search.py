from itertools import combinations,product
from collections import defaultdict
cost=0
def tick(n=1):
    global cost
    assert cost+n<=950000
    cost+=n
def cases(m,n,w):
    by=defaultdict(list)
    for z in product(range(m),repeat=n):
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
for m,n in [(3,6),(3,7),(3,8),(3,9),(3,10),(4,6),(4,7),(4,8)]:
    for w in range(m,min(m+3,n)+1):
        if cost+m**n>880000:break
        found=cases(m,n,w)
        print(m,n,w,cost,found,flush=True)
        if found:quit()
