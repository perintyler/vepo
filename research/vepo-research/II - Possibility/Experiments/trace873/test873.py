from trace873 import *
from random import Random
rng=Random(873)
w=Budget()
hits=0
for _ in range(80):
    W={i:rng.randint(1,4) for i in range(1,6)}
    local=[]
    for j in range(6):
        a,b,c=rng.sample(sorted(W),3)
        local.append(({a,b} if j%2 else {a},{c},{6} if j%3 else {7}))
    k=rng.randint(1,6)
    dd,S,t=build(sorted(W),local,W,k,w)
    for ext in (set(),{6},{7},{6,7}):
        cost={}
        for mask in range(32):
            m=frozenset(i for i in W if mask>>(i-1)&1)
            w.charge('oracle',len(cost)+1)
            if not m:cost[m]=0
            elif all(not r<=m or a&m or e&ext for r,a,e in local):
                prev=[v for p,v in cost.items() if p<m and sum(W[i] for i in m-p)<=k]
                if prev:cost[m]=1+min(prev)
            assert dd.match(S[-1],m|ext)==(m in cost)
            if m in cost:
                blocks=trace(dd,S,set(W),m|ext,k,w)
                assert len(blocks)==cost[m] and set().union(*blocks)==m
                hits+=1
print(hits,w)
