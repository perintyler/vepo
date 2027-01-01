from choices200 import *
from products import bits
from atomic_groups import union
from paired_costs import inverse
from random import Random
from collections import deque
rng=Random(200)
for i in range(64):
    p={}
    for j in range(rng.randint(1,7)):
        r=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=r|union(p[b] for b in bits(r))
    if not i:p={1:0,2:0,4:0,8:7}
    n,reg,ties,rep,lo,endpoint,bound,sim,*_=policy(p)
    s=inverse(p)
    costs={}
    for x in range(sum(p)+1):
        if any(p[b]&~x for b in bits(x)):continue
        d={x:0}
        q=deque([x])
        while q:
            t=q.popleft()
            for b in p:
                W.charge("BFS",2,4000000)
                for v in (t|b|p[b],t&~(b|s[b])):
                    if v not in d:d[v]=d[t]+1;q.append(v)
        costs[x]=(max(d[0],d[sum(p)]),sum(d.values()))
    opt=min(v[1] for v in costs.values())
    a={x:max(j*n,k-opt)for x,(j,k) in costs.items()}
    assert len(a)==n and min(a.values())==a[rep]==reg and ties==list(a.values()).count(reg)
    assert min(a[0],a[sum(p)])==endpoint and lo==min(j for j,k in costs.values()) and sim==((lo,opt) in costs.values())
    if not i:print(costs)
p={1<<i:(7<<(i-3) if i%4==3 else 0) for i in range(16)}
res=policy(p)
print(res,W)
assert res[4]==3 and not res[7]
