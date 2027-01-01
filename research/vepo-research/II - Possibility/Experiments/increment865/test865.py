from increment865 import *
from itertools import product
from random import Random
rng=Random(863)
used=skipped=hits=0
for _ in range(160):
    n=4
    V=range(1,n+1)
    A={i:rng.choice([True,False]) for i in V}
    C={i:not v for i,v in A.items()}
    def row():return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(rng.randint(1,3)))
    K=[(0,row(),1) for j in range(rng.randrange(7))]
    H={c for c in [row() for j in range(5)] if valid(A,[c]) and valid(C,[c])}
    obs={j:q for j,(_,q,v) in enumerate(K)}
    L,U=sorted(rng.choices(range(5),k=2))
    expected=set()
    for s in product([True,False],repeat=n):
        f=dict(zip(V,s))
        if valid(f,H) and L<=sum(A[i]!=f[i] for i in A)<=U:
            active=labels(f,obs)
            expected.add(tuple(j in active for j in obs))
    try:lift(A,H,K,Budget())
    except OverflowError:skipped+=1;continue
    used+=1
    for rank,y in enumerate(sorted(expected)):
        r={}
        f=at(A,C,H,K,L,U,rank,r)
        assert r['volume']==len(expected) and tuple(j in labels(f,obs) for j in obs)==y
        hits+=1
    if not expected:assert at(A,C,H,K,L,U,0,{}) is None
print(used,skipped,hits)
A={1:False,2:False,3:False}
H={(-1,2),(1,-2)}
K=[(0,(1,),1),(0,(-2,),1),(0,(3,),1)]
p=Prefix(A,H,K,1,Budget())
assert p.cache==(4,2)
for j,value,expected in [(0,True,(2,0)),(1,True,(2,2)),(2,True,(2,1))]:
    res,u=p.trial(j,value)
    assert res==expected
    p.undo(u)
    assert p.count()==p.cache==(4,2)
print('undo checked')
