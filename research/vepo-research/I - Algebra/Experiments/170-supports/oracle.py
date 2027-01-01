from divide import *
from guards import *
from itertools import product,combinations
from collections import Counter
from random import Random
from realize import realize
K=Leaf(7,b'a')
P=Guard.PRESENT
def universe():
    R=(b'a',b'b')
    for n in range(3):
        for names in combinations(R,n):
            for tests in product([None,K,P,Guard.ANY],repeat=n):
                ins=tuple((p,v) for p,v in zip(names,tests) if v)
                vars=[Original(p) for p,v in ins if v is P]
                for terms in product([None,K]+vars,repeat=n):
                    if all(terms.count(v)<=1 for v in vars):
                        yield Plan(names,ins,tuple((p,v) for p,v in zip(names,terms) if v))
U=list(universe())
assert len(U)==len(set(U))
V=set(U)
from supports import solve,contained
from test_supports import extend
c=Counter()
for p in U:
    groups={}
    for x in U:
        t=compose(p,x)
        if t is not None:groups.setdefault(t,[]).append(x)
    for t in U:
        z=solve(p,t)
        assert (z is None)==(t not in groups)
        if z is None:continue
        assert z.least and z.repair in groups[t]
        assert all(contained(z.repair.roots,x.roots) for x in groups[t])
        c['flat']+=1
print(c,flush=True)
rng=Random(169)
paths=(b'a',b'a/x',b'a/y',b'b',b'b/z',b'b/z/0')
atoms=([put(p,K,t) for t in [*Guard,K] for p in paths]+[delete(p) for p in paths]+
       [move(p,q) for p in paths for q in paths if p!=q])
for _ in range(6000):
    p,x,y=[rng.choice(atoms) for i in range(3)]
    for a,b in [(p,x),(p,compose(x,y)),(compose(p,x),y)]:
        t=compose(a,b)
        if not t:continue
        z=solve(a,t)
        assert z and contained(z.forced,b.roots)
        if z.least:assert contained(z.repair.roots,b.roots)
        assert realize(z.repair) is not None
        c['nested']+=1
for p in [delete(b'b'),put(b'b',K),move(b'b',b'b/0'),move(b'b/0',b'b'),move(b'b',b'c')]:
    t=extend(p)
    z=solve(p,t)
    assert z.least==(len(p.roots)==1 and b'b' in dict(p.outputs))
    for x in [z.repair,z.alternative]:
        if x is not None:
            assert compose(p,x)==t
            assert realize(x)
            c['exception']+=1
print(c,flush=True)
