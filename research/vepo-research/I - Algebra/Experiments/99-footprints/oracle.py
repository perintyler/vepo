from itertools import product,combinations
from collections import Counter
from game import Audit
from footprints import Footprints
from random import Random
C=Counter()
def change(s,i,v):
    return s[:i]+(v,)+s[i+1:]
def run(ranks,H,b):
    n=len(ranks)
    universe=sorted(product((True,False,None),repeat=n),key=lambda x:x.count(None))
    forced=set()
    for s in universe:
        possible={next((r for x,r in zip(s,ranks) if x is False or (x is None and flag)),None) for flag in (False,True)}
        if len(possible)==1:forced.add(s)
    viable=forced
    checks=0
    for turn in range(len(universe)+1):
        value={}
        for s in universe:
            if s in viable:value[s]=0
            else:
                value[s]=min((1+max(value[change(s,i,True)],value[change(s,i,False)])
                              for i,x in enumerate(s) if x is None),default=n+1)
        nextset=set()
        for s in viable:
            safe=True
            known=[i for i,v in enumerate(s) if v is not None]
            for e in H:
                u=list(s)
                for j in e:u[j]=None
                checks+=1
                if value[tuple(u)]>b:safe=False;break
            if safe:nextset.add(s)
        if nextset==viable:break
        viable=nextset
    else:assert False
    assert checks<=5000000
    C.update(transitions=checks,params=1,states=len(value),safe=len(viable),rounds=turn+1)
    assert checks<=3000000
    game=Footprints(ranks,H,b)
    d=max(map(len,H),default=0)
    for s,v in value.items():
        f=[i for i,c in enumerate(s) if c is False]
        u=[i for i,c in enumerate(s) if c is None]
        plan=game.repair(f,u)
        assert len(plan)==v,(ranks,H,b,s,v,plan)
        assert game.viable(f,u)==(s in viable)
        for outcomes in product((False,True),repeat=len(plan)):
            x=list(s)
            for j,t in zip(plan,outcomes):x[j]=t
            assert tuple(x) in viable
            C['reply_vectors']+=1
        if d:
            robust=Audit(ranks,d,b,s).needed()
            assert v<=robust
            C.update(improved=robust>v,saved=robust-v,required=v)
    if n==4 and len(set(ranks))==1:
        for s in forced-viable:
            f={i for i,x in enumerate(s) if x is False}
            u={i for i,x in enumerate(s) if x is None}
            if all(not f<=set().union(*g) or len(u.union(*g))<=b*k for k in range(1,len(H)+1) for g in combinations(H,k)):
                C['static_wrong']+=1
                assert len(H)>=3
for n in (2,3,4):
    edges=list(combinations(range(n),2))
    for mask in range(1<<len(edges)):
        H=[e for i,e in enumerate(edges) if mask>>i&1]
        for ranks in ([0]*n,range(n)):run(ranks,H,2)
print(C)
rng=Random(992)
for j in range(80):
    n=rng.randint(3,6)
    b=rng.randint(1,min(3,n))
    H=[rng.sample(range(n),rng.randint(1,b)) for _ in range(rng.randint(1,7))]
    run(sorted(rng.randrange(3) for _ in range(n)),H,b)
print(C)
