from owners import Owners,matching_counts
from footprints import Footprints
from itertools import product, combinations, permutations
from collections import Counter
from random import Random
rng=Random(105)
C=Counter()
def one(r,H,o,s,g):
    f={i for i,v in enumerate(s) if v is False}
    u={i for i,v in enumerate(s) if v is None}
    a=Owners(r,H,o,s)
    k=a.needed()
    entries,due=a.problem()
    counts=matching_counts(entries,due)
    expect=[0]*(k+1)
    for seq in permutations(entries,k):
        if all(x[0]<=t for x,t in zip(seq,due)):
            expect[len({x[2] for x in seq})]+=1
    assert counts==expect
    assert k==len(g.repair(f,u))
    winners={q for q in combinations(sorted(u),k) if g.viable(f,u-set(q))}
    cost=lambda q:len({o[i] for i in q})
    best=min(map(cost,winners))
    assert best==next(i for i,c in enumerate(counts) if c)
    for method in ('auto','slots','subsets','earliest'):
        plan=a.plan(method)
        assert tuple(sorted(plan)) in winners
        if method!='earliest':assert cost(plan)==best
        C.update(plans=1)
    C.update(cases=1,matchings=sum(counts),optimal=best,earliest=cost(a.plan('earliest')))
for n in range(1,5):
    E=list(combinations(range(n),2))
    for m in range(1<<len(E)):
        H=[e for j,e in enumerate(E) if m>>j&1]+[(i,) for i in range(n)]
        r=list(range(n))
        g=Footprints(r,H,2)
        for s in product((True,False,None),repeat=n):
            one(r,H,[rng.randrange(3) for i in r],s,g)
print(C,flush=True)
for _ in range(120):
    n=rng.randint(4,8)
    E=list(combinations(range(n),2))+[(i,) for i in range(n)]
    H=rng.sample(E,rng.randint(1,len(E)))
    r=[rng.randrange(3) for i in range(n)]
    g=Footprints(r,H,2)
    for j in range(30):
        s=[rng.choice((False,True,None,None)) for i in r]
        one(r,H,[rng.randrange(4) for i in r],s,g)
print(C)
