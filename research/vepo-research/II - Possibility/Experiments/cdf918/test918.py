from cdf918 import *
from random import Random
rng=Random(916)
yes=refused=checks=0
for i in range(180):
    V=list(range(1,7))
    a=dict.fromkeys(V,False)
    b={j:rng.choice([True,True,False]) for j in V}
    def term(n):return tuple(rng.choice([-1,1])*rng.choice(V) for _ in range(n))
    rows={q for q in (term(3) for _ in range(13)) if valid(a,[q]) and valid(b,[q])}
    rows.update(pins(a)&pins(b))
    chunks=[(0,term(2),1) for _ in range(rng.randrange(2,11))]
    obs={j:q for j,(_,q,_) in enumerate(chunks)}
    D=sum(b.values())
    L=rng.randrange(D+1)
    H=rng.randrange(L,D+1)
    try:idx=Dual(a,b,rows,chunks,L,H,{})
    except OverflowError as exc:
        assert str(exc) in ['hidden cycle','hidden width','weighted hidden class']
        refused+=1
        continue
    yes+=1
    q=set(rng.sample(range(len(chunks)),rng.randrange(len(chunks))))
    events=[set(),q,q,q|{0},{0},{1}]
    x=joint(idx,events,{})
    oracle=set()
    for vs in product([False,True],repeat=6):
        y=dict(zip(V,vs))
        if L<=sum(vs)<=H and valid(y,rows):oracle.add(frozenset(labels(y,obs)))
    u=[0]*64
    for z in oracle:u[sum(1<<i for i,ids in enumerate(events) if ids<=z)]+=1
    assert x==u
    checks+=sum(x)
a=dict.fromkeys(range(1,7),False)
b=dict.fromkeys(a,True)
K=[(0,(i,i),1) for i in a]
assert joint(Dual(a,b,set(),K,0,6,{}),[{j} for j in range(6)],{})==[1]*64
print(yes,refused,checks)
for a,b in product(range(5),repeat=2):
    pool=Circuit(Budget())
    x=pool._gate(False,(0,0),(0,a))
    y=pool._gate(False,(0,0),(0,b))
    root=pool._gate(True,(x,0),(y,0))
    for d in range(-1,a+b+2):
        expected=sum(i+j<=d for i in [0,a] for j in [0,b])
        assert cdf(pool,list(range(1,root+1)),[(root,0)],d,Budget())==[(4,expected)]
print('hole controls')
