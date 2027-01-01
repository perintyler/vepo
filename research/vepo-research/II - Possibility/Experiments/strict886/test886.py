from strict886 import *
from random import Random
rng=Random(886)
checks=0
for _ in range(60):
    W={i:rng.randint(1,6) for i in range(1,7)}
    k=rng.randint(1,6)
    local=[]
    for j in range(rng.randrange(8)):
        a,b,c=rng.sample(sorted(W),3)
        local.append(({a,b} if j%2 else {a},{c},{7} if j%3 else {8}))
    w=Budget()
    dd=Saturate(sorted(W),local,W,k,w)
    for ext in (set(),{7},{8},{7,8}):
        prev,_,_=reachable(sorted(W),local,ext,W,k,w)
        for mask in prev:
            if not mask:continue
            def weight(m):return sum(W[i] for i in W if m>>(i-1)&1)
            target=ext|{i for i in W if mask>>(i-1)&1}
            step=one(dd,target)
            assert step<=set(W)&target and dd.match(dd.layers[-1],target-step)
            assert sum(W[j] for j in step)==min(weight(mask^m) for m in prev if m!=mask and m&mask==m)
            checks+=1
d=Saturate([1,2],[],{1:1,2:1},2,Budget())
assert d.layers[-1]==1 and len(one(d,{1,2}))==1
print(checks)
