from saturate885 import *
from random import Random
rng=Random(885)
n=0
for _ in range(120):
    W={i:rng.randint(1,6) for i in range(1,7)}
    k=rng.randint(1,6)
    local=[]
    for j in range(rng.randrange(8)):
        a,b,c=rng.sample(sorted(W),3)
        local.append(({a,b} if j%2 else {a},{c},{7} if j%3 else {8}))
    w=Budget()
    dd=Saturate(sorted(W),local,W,k,w)
    cuts=list(dd.exclusions())
    choices={i:rng.choice([True,False]) for i in dd.ids if rng.randrange(3)==0}
    nonseed=dd.apply('diff',dd.legal,dd.cube({dd.pos[i]:v for i,v in choices.items()}))
    arbitrary=dd.solve(dd.legal,nonseed)
    for ext in (set(),{7},{8},{7,8}):
        prev,_,_=reachable(sorted(W),local,ext,W,k,w)
        seen=[]
        for mask in range(64):
            inside={i for i in W if mask>>(i-1)&1}
            target=ext|inside
            assert dd.match(dd.layers[-1],target)==(mask in prev)
            assert (dd.match(dd.legal,target) and valid({i:i in target for i in dd.ids},cuts))==(mask in prev)
            ok=all(not a<=inside or p&inside or t&ext for a,p,t in local)
            seed=all((i in target)==v for i,v in choices.items())
            expect=ok and (seed or any(p<inside and sum(W[i] for i in inside-p)<=k for p in seen))
            if expect:seen.append(inside)
            assert dd.match(arbitrary,target)==expect
            n+=1
print(n)
