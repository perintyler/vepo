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
c=Counter()
M={p:{t:compose(p,t) for t in U} for p in U}
assert all(z is None or z in V for row in M.values() for z in row.values())
for p in U:
    b=section(p,K)
    assert b in V and M[M[p][b]][p]==p and M[M[b][p]][b]==b
    post=set(M[p].values())
    pre={M[q][p] for q in U}
    both={w for q in pre if q is not None for w in M[q].values()}
    for t in U:
        f=finish(p,t);g=prepare(p,t);h=sandwich(p,t)
        assert (f is not None)==(t in post)
        assert (g is not None)==(t in pre)
        if t in both:assert h is not None
        if h and t not in both:
            assert p.roots!=t.roots
            assert all(realize(x) is not None for x in h)
            c['extra']+=1
        assert (t in post and p in M[t].values())==(right_class(p)==right_class(t))
        assert (t in pre and M[p].get(t)==p or t in pre and any(M[v][t]==p for v in U))==(left_class(p)==left_class(t))
        c['post']+=int(t in post);c['pre']+=int(t in pre);c['both']+=int(t in both)
print(len(U),len(U)**2,c,flush=True)
rng=Random(169)
paths=(b'a',b'a/x',b'a/y',b'b',b'b/z',b'b/z/0')
atoms=([put(p,K,t) for t in [*Guard,K] for p in paths]+[delete(p) for p in paths]+
       [move(p,q) for p in paths for q in paths if p!=q])
for _ in range(6000):
    left,p,right=[rng.choice(atoms) for i in range(3)]
    x=compose(left,p);y=compose(p,right);z=compose(x,right)
    if x:assert prepare(p,x);c['nestedpre']+=1
    if y:assert finish(p,y);c['nestedpost']+=1
    if z:assert sandwich(p,z);c['nestedboth']+=1
print(c)
