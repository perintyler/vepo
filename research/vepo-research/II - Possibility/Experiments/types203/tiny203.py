from typed203 import *
from random import Random
from collections import deque
from atomic_groups import union
rng=Random(203)
w=Work()
for i in range(100):
    p={}
    for j in range(rng.randint(1,7)):
        m=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=m|union(p[b] for b in bits(m))
    if i==0:p={1:0,2:0,4:3,8:3,16:15,32:15}
    g=groups(p)
    rows=classes(g,w)
    if not i:print(solve(g,rows,0,3,51,w),w)
    u=sum(p)
    for x in range(u+1):
        if any(p[b]&~x for b in bits(x)):continue
        q=deque([x])
        dist={x:0}
        while q:
            t=q.popleft()
            for b in p:
                w.charge("BFS",2,5000000)
                for z in (t|p[b]|b,t&~(b|g.succ[b])):
                    if z not in dist:dist[z]=dist[t]+1;q.append(z)
        for y in dist:
            for m in (u,rng.getrandbits(len(p))):
                word=solve(g,rows,x,y,m,w)
                w.charge("checks",len(dist))
                assert len(word)==min(v for z,v in dist.items() if not (z^y)&m)
                w.charge("goals",1)
print(w)
