from joint206 import *
from random import Random
from collections import deque
rng=Random(205)
for i in range(80):
    p={}
    for j in range(rng.randint(1,7)):
        m=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=m|union(p[b] for b in bits(m))
    s=inverse(p)
    n,r,k,u,a,b,c=cube(p)
    check=lower(p)
    ranks=[]
    for x in range(sum(p)+1):
        if any(p[t]&~x for t in bits(x)):continue
        d={x:0}
        q=deque([x])
        while q:
            t=q.popleft()
            W.charge("BFS",len(p)*2,4000000)
            for z in p:
                for y in (t|p[z]|z,t&~(z|s[z])):
                    if y not in d:d[y]=d[t]+1;q.append(y)
        assert a<=b<=sum(d.values())<=u and check<=sum(d.values())*(1<<len(p))
        ranks.append(max(d[0],d[sum(p)]))
    assert len(ranks)==n and r==min(ranks) and ranks.count(r)==k
print(W)
gain=sum(max(0,2*(x&15).bit_count()-5,2*(x>>4).bit_count()-3)for x in range(64))
assert phi(6)==38<gain==39
print("signs",phi(6),gain)
assert gain(((3,0),(3,1)))==(7,4)
