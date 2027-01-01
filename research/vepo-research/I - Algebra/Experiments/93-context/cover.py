from context import contextual,obstruction,Copy
from itertools import combinations,chain
from random import Random
from collections import Counter
C=Counter()
def subsets(xs):
    return [frozenset(x for i,x in enumerate(xs) if m>>i&1) for m in range(1<<len(xs))]
def check(k,F,S,needed):
    z=obstruction(range(k),F,S)
    assert bool(z)==needed
    if z:
        assert isinstance(contextual(*z,S),Copy) and not isinstance(contextual(*z,F),Copy)
    C.update(cases=1,incomplete=needed)
def residual(F,S):
    V={frozenset(F)}|{frozenset(s for s in F if (i in s)==b) for i in range(3) for b in (0,1)}
    for a in V:
        if any(a&b and not a&b&S for b in V):return True
        for sub in subsets(list({b for b in V if b and b<a})):
            left=a.difference(*sub)
            if left and not left&S and len(left)+sum(map(len,sub))==len(a):return True
    return False
for F in subsets(subsets(range(3))):
    for S in subsets(tuple(F)):check(3,F,S,residual(F,S))
print(C)
def reduction(n,family):
    U=frozenset(range(n))
    if frozenset().union(*family)!=U:
        family=[{0,1},{1,2}]
        U=frozenset(range(3))
        n=3
    opt=any(frozenset().union(*sel)==U and sum(map(len,sel))==n for sel in subsets(list(map(frozenset,family))))
    sets=list(family)+[{n+j} for j in range(3)]
    S={frozenset(i for i,c in enumerate(sets) if j in c) for j in range(n+3)}
    assert all(any(i not in s and j not in s for s in S) for i in range(len(sets)) for j in range(len(sets)))
    check(len(sets),S|{frozenset()},S,opt)
for family in subsets(subsets(range(3))[1:])[1:]:reduction(3,family)
rng=Random(939)
for _ in range(500):
    n=rng.randint(3,7)
    reduction(n,rng.sample(subsets(range(n))[1:],rng.randint(2,min(8,2**n-1))))
print(C)
