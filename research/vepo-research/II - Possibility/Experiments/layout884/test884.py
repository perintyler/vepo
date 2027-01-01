from layout884 import *
from random import Random
rng=Random(883)
n=0
for _ in range(120):
    W={i:rng.randint(1,6) for i in range(1,7)}
    k=rng.randint(1,6)
    local=[]
    for j in range(rng.randrange(8)):
        a,b,c=rng.sample(sorted(W),3)
        local.append(({a,b} if j%2 else {a},{c},{7} if j%3 else {8}))
    w=Budget()
    dd=trial884(sorted(W),local,W,k,format(_%8,"03b"),{})
    cuts=list(dd.exclusions())
    for ext in (set(),{7},{8},{7,8}):
        prev,_,_=reachable(sorted(W),local,ext,W,k,w)
        for mask in range(64):
            target=ext|{i for i in W if mask>>(i-1)&1}
            assert dd.match(dd.layers[-1],target)==(mask in prev)
            assert (dd.match(dd.legal,target) and valid({i:i in target for i in dd.ids},cuts))==(mask in prev)
            n+=1
print(n)
