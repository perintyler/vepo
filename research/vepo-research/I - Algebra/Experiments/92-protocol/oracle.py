from protocol import protocol
from refine import join
from itertools import product
from collections import Counter
C=Counter()
def run(plans):
    h=protocol(plans)
    g=protocol(plans,force_orbits=True)
    assert g.classes==h.classes
    S=[list(product(range(2),repeat=n)) for n in h.sizes]
    def table(plan,v):
        def emit(bits):
            r=[]
            a=iter(v)
            for stage in plan:
                if len(stage)==1:r.extend(next(a) for _ in range(stage[0]))
                else:
                    for j,d in enumerate(stage[1:]):
                        block=[next(a) for _ in range(d)]
                        if bits[stage[0]]==j:r.extend(block)
            return tuple(r)
        return tuple(emit(x) for x in product(range(2),repeat=2))
    tables=[{v:table(p,v) for v in domain} for domain,p in zip(S,plans)]
    yes=set()
    for data in product(*S):
        ok=len({t[v] for t,v in zip(tables,data)})==1
        if ok:yes.add(data)
        for b in (False,True):
            out,width,wire=h.emit(list(map(bytes,data)),board=b)
            assert h.decide(wire,board=b)==ok
            assert ok==out and len(wire)==(width+7)//8
        ms=[g.message(i,v) for i,v in enumerate(data)]
        assert ok==(None not in ms and len(set(ms))==1)
        C['tuples']+=1
    c=h.classes
    assert len(yes)==(0 if c is None else 2**c)
    for i,n in enumerate(h.sizes):
        residuals={frozenset(d[:i]+d[i+1:] for d in yes if d[i]==v) for v in S[i]}
        assert len(residuals)==(1 if c is None else 2**c+(n>c))
        C['residuals']+=1
    C.update(cases=1,constant=c is None,hub=h.hub is not None,
             neither=c is not None and h.hub is None and join(plans[0],plans[1]) is None)
A=[(1,),(0,0,1),(0,1,0),(1,1,0),(1,0,1)]
P=[p for i in range(3) for p in product(A,repeat=i)]
for p,q in product(P,repeat=2):run([p,q])
for v in product(A,repeat=3):run([(g,) for g in v])
for x in range(2):
    w=(x,1,0);z=(x,0,1)
    run([(w,(1,),z),(z,(1,),w)])
run([[(0,0,1),(1,0,1)],[(1,0,1),(0,0,1)]])
assert C['tuples']<=80000
print(C)
for p in product(A,repeat=3):
    for q in set(__import__('itertools').permutations(p)):
        run([p,q])
from random import Random
rng=Random(927)
for _ in range(180):
    p=rng.choices(A,k=2)
    run([p,rng.sample(p,len(p)),rng.sample(p,len(p))])
assert C['tuples']<=80000
print(C)
