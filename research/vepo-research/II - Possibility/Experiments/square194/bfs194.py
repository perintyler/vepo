from engine194 import *
from random import Random
from collections import deque
rng=Random(194)
for z in range(100):
    p={}
    for i in range(rng.randint(1,7)):
        r=rng.getrandbits(i)&rng.getrandbits(i)
        p[1<<i]=r|union(p[b] for b in bits(r))
    s=inverse(p)
    d,H,A,metrics=solve(p,z%2)
    vals=range(sum(p)+1)
    V=[x for x in vals if all(not p[b]&~x for b in bits(x))]
    hist=Counter()
    for x in vals:
        dist={}
        q=deque()
        if x in V:
            dist[x]=0
            q.append(x)
        while q:
            t=q.popleft()
            for b in p:
                W.charge('BFS',2,5000000)
                for u in (t|b|p[b],t&~(b|s[b])):
                    if u not in dist:dist[u]=dist[t]+1;q.append(u)
        hist.update(dist.values())
        for y in vals:
            W.charge("table",1)
            assert d.evaluate(H,x,y)==dist.get(y),(x,y,p,z)
    assert hist==d.histogram(H)[2]
    W.charge('legal',sum(hist.values()))
print(W)
