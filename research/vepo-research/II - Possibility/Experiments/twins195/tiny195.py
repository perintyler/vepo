from factor195 import *
from random import Random
from collections import deque
rng=Random(195)
for i in range(100):
    p={}
    for j in range(rng.randint(1,7)):
        a=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=a|union(p[b] for b in bits(a))
    s=inverse(p)
    h=max(p,key=lambda b:s[b].bit_count()) if i%2 else rng.choice(list(p))
    hist,f,stats=factor(p,h)
    truth=Counter()
    for x in range(sum(p)+1):
        if any(p[b]&~x for b in bits(x)):continue
        d={x:0}
        q=deque([x])
        while q:
            t=q.popleft()
            for b in p:
                W.charge('bfs',2,5000000)
                for u in (t|b|p[b],t&~(b|s[b])):
                    if u not in d:d[u]=d[t]+1;q.append(u)
        for y,v in d.items():
            assert f(x,y)==v,(p,h,x,y,v,f(x,y))
            truth[v]+=1
    assert hist==truth,(p,h,hist,truth)
    W.charge('checked',sum(hist.values()))
print(W)
