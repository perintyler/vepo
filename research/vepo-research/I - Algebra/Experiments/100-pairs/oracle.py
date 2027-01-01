from pairs import PairAudit
from footprints import Footprints
from itertools import product,combinations
from collections import Counter
from random import Random
rng=Random(1001)
C=Counter()
def check(n,edges):
    game=Footprints([0]*n,edges,2)
    C.update(graphs=1)
    for s in product((True,False,None),repeat=n):
        f={i for i,x in enumerate(s) if x is False}
        u={i for i,x in enumerate(s) if x is None}
        v=len(game.repair(f,u))
        d=PairAudit(n,edges,s)
        assert v==d.needed(),(n,edges,s,v,d.needed())
        assert d.repair(lambda i: True)==(not f)
        assert d.work['queries']==v
        C.update(cases=1,queries=v)
    raw=[rng.choice((True,False)) for _ in range(n)]
    d=PairAudit(n,edges)
    assert d.repair(raw.__getitem__)==all(raw)
    for _ in range(50):
        e=rng.choice(edges or [()])
        for i in e:raw[i]=rng.choice((True,False))
        before=d.work['queries']
        assert d.step(e,raw.__getitem__)==all(raw)
        assert d.work['queries']<=before+2
        f={i for i,x in enumerate(d._status) if x is False}
        u={i for i,x in enumerate(d._status) if x is None}
        assert game.viable(f,u)
        C.update(steps=1)
for n in range(1,6):
    E=list(combinations(range(n),2))
    for mask in range(1<<len(E)):check(n,[e for i,e in enumerate(E) if mask>>i&1])
print(C,flush=True)
for _ in range(120):
    n=rng.randint(3,7)
    E=list(combinations(range(n),2))+[(i,) for i in range(n)]
    check(n,rng.sample(E,rng.randint(1,len(E))))
print(C)
