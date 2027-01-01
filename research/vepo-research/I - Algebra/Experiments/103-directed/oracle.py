from directed import Directed
from footprints import Footprints
from threshold import Threshold
from random import Random
from itertools import product,combinations
from collections import Counter
rng=Random(1031)
C=Counter()
def check(r,H):
    n=len(r)
    g=Footprints(r,H,2)
    t=Threshold(r,H,2)
    C.update(graphs=1)
    for s in product((True,False,None),repeat=n):
        f={i for i,v in enumerate(s) if v is False}
        u={i for i,v in enumerate(s) if v is None}
        expected=len(g.repair(f,u))
        a=Directed(r,H,s)
        assert a.needed()==expected,(r,H,s,a.needed(),expected)
        q=[]
        def test(i):
            q.append(i)
            return True
        assert a.repair(test)==min((r[i] for i in f),default=None)
        assert len(q)==expected and g.viable(f,u-set(q))
        if not u:assert t.locations(f)==a.deferrable(),(r,H,s)
        for replies in product((True,False),repeat=len(q)):
            assert g.viable(f|{i for i,v in zip(q,replies) if not v},u-set(q))
            C.update(replies=1)
        C.update(states=1,queries=expected)
    raw=[rng.choice((False, True)) for i in r]
    a=Directed(r,H)
    a.repair(raw.__getitem__)
    for j in range(30):
        e=rng.choice(H or [()])
        for i in e:raw[i]=rng.choice((False,True))
        ans=a.step(e,raw.__getitem__)
        assert ans==min((v for i,v in enumerate(r) if not raw[i]),default=None)
        f={i for i,v in enumerate(a._status) if v is False}
        u={i for i,v in enumerate(a._status) if v is None}
        assert g.viable(f,u)
        assert a.deferrable()=={i for i in range(n) if i not in u|f and g.viable(f,u|{i})}
        C.update(steps=1)
for n in range(1,5):
    E=list(combinations(range(n),2))
    for m in range(1<<len(E)):
        H=[e for j,e in enumerate(E) if m>>j&1]
        for k in range(1<<(n-1)):
            check([(k%(1<<i)).bit_count() for i in range(n)],H)
print(C,flush=True)
for _ in range(90):
    n=rng.randint(3,7)
    E=list(combinations(range(n),2))+[(i,) for i in range(n)]
    H=rng.sample(E,rng.randint(0,len(E)))
    check([rng.randint(-1,2) for _ in range(n)],H)
print(C)
