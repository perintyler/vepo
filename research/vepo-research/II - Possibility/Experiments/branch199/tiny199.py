from mean199 import *
from random import Random
from collections import deque
rng=Random(199)
for i in range(80):
    p={}
    for j in range(rng.randint(1,7)):
        m=rng.getrandbits(j)&rng.getrandbits(j)
        p[1<<j]=m|union(p[b] for b in bits(m))
    s=inverse(p)
    vals=median(p,rng.choice(list(p)))
    n,total,k,z,opt,old,new,worst=vals
    costs={}
    for x in range(sum(p)+1):
        if any(p[b]&~x for b in bits(x)):continue
        q=deque([x])
        d={x:0}
        while q:
            t=q.popleft()
            for b in s:
                W.charge("bfs",2,4000000)
                for u in (t|p[b]|b,t&~(b|s[b])):
                    if u not in d:d[u]=d[t]+1;q.append(u)
        costs[x]=sum(d.values())
    assert min(costs.values())==costs[z]==opt and max(costs.values())==worst
    assert n==len(costs) and k==list(costs.values()).count(opt)
    assert old==costs[0] and new==costs[sum(p)] and total==sum(costs.values())
    for x in costs:
        for b in p:
            if not x&b and not s[b] and not p[b]&~x and any(p[b]==p[t]|t for t in p):
                assert costs[x]>=costs[x|b]
                W.charge('weak',1)
print(W)
