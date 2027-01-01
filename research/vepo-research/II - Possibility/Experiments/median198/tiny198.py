from project198 import *
from random import Random
from products import bits
from atomic_groups import union
from collections import deque
r=Random(198)
for i in range(100):
    p={}
    for j in range(r.randint(1,7)):
        m=r.getrandbits(j)&r.getrandbits(j)
        p[1<<j]=m|union(p[b] for b in bits(m))
    if i==0:p={1:0,2:0,4:0,8:0,16:15,32:8,64:8,128:8}
    d,h,vals,stats=score(p)
    n,total,k,z,opt,*_=vals
    sums={}
    for x in range(sum(p)+1):
        if any(p[b]&~x for b in bits(x)):
            assert at(d,h,x)==None
            continue
        q=deque([x])
        dist={x:0}
        while q:
            t=q.popleft()
            for b in p:
                W.charge("bfs",2,5000000)
                for y in (t|b|p[b],t&~(b|d.succ[b])):
                    if y not in dist:dist[y]=dist[t]+1;q.append(y)
        sums[x]=sum(dist.values())
        assert sums[x]==at(d,h,x)
    assert n==len(sums) and total==sum(sums.values()) and opt==min(sums.values())
    assert k==list(sums.values()).count(opt) and sums[z]==opt
    W.charge("sources",n)
    if i==0:
        print(vals,stats,sums[232])
        assert sums[232]<=212 and sums[0]==sums[255]>=215
print(W)
