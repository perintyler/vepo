from table204 import *
from random import Random
from atomic_groups import union
rng=Random(204)
for i in range(80):
    p={}
    for j in range(rng.randint(1,7)):
        m=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=m|union(p[b] for b in bits(m))
    s=inverse(p)
    h,stats=compute(p)
    expected=Counter()
    for x in range(sum(p)+1):
        if any(p[b]&~x for b in bits(x)):continue
        dist={x:0}
        todo=deque([x])
        while todo:
            a=todo.popleft()
            W.charge('bfs',len(p)*2,4000000)
            for b in p:
                for y in (a|p[b]|b,a&~(s[b]|b)):
                    if y not in dist:dist[y]=dist[a]+1;todo.append(y)
        expected.update(dist.values())
    assert h==expected,(p,h,expected)
    W.charge('tested',sum(h.values()))
print(W)
