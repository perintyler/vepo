"""Exact checks of sparse orbits, generator comparisons and route distributions."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product, permutations

if not __debug__:
    raise SystemExit("enable assertions")


def power(xs):
    return [s for k in range(len(xs)+1) for s in combinations(xs,k)]


def act(x,r):
    return tuple(x[j] for j in r)


def orbit(x,gs):
    seen = {x}
    stack = [x]
    while stack:
        w = stack.pop()
        for g in gs:
            y = act(w,g)
            if y not in seen:
                stack.append(y)
                seen.add(y)
    return frozenset(seen)


def signature(family,words,sites):
    out = []
    for x in words:
        ys = [act(x,r) for r in family]
        for js in sites:
            freq = Counter(act(y,js) for y in ys)
            out.append(frozenset((y,Fraction(n,len(ys))) for y,n in freq.items()))
    return tuple(out)


def supports(sig):
    return tuple(frozenset(y for y,_ in row) for row in sig)


def edges(gs,words,orbits):
    return all(act(x,g) in o for x,o in zip(words,orbits,strict=True) for g in gs)


sites = tuple(range(3))
symmetric = tuple(permutations(sites))
cyclic = tuple(sites[j:]+sites[:j] for j in sites)
groups = {}
for gs in power(symmetric):
    groups.setdefault(tuple(sorted(orbit(sites,gs))),gs)
assert len(groups)==6
checked = 0
for q in (2,3):
    words = list(product(range(q),repeat=3))
    for k in range(4):
        tests = [js for js in power(sites) if len(js)<=k]
        if k>=2:
            tests += [(2,2),(2,0)]
        sparse = [x for x in words if sum(v!=0 for v in x)<=k]
        rows = [(gs,[orbit(x,gs) for x in sparse],signature(z,sparse,tests),
                 signature(z,words,tests)) for z,gs in groups.items()]
        for (g,u,ss,s),(h,v,tt,t) in combinations_with_replacement(rows,2):
            assert (u==v)==(edges(g,sparse,v) and edges(h,sparse,u))
            assert (u==v)==(supports(ss)==supports(tt))==(supports(s)==supports(t))==(s==t)
            checked+=1
print("group and width comparisons",checked)

words = list(product(range(2),repeat=3))
sig = signature(cyclic,words,power(sites))
assert sig==signature(symmetric,words,power(sites))
for biased in (cyclic+((1,0,2),),cyclic+(sites,)):
    t = signature(biased,words,power(sites))
    assert supports(sig)==supports(t) and sig!=t
print("same binary support, changed probabilities with a duplicate or a new element")

families = [f for m in (1,2) for f in combinations_with_replacement(product(range(4),repeat=2),m)]
checked = 0
for k in range(3):
    words = [(0,1,*x) for x in product(range(2),repeat=2)]
    sparse = [x for x in words if sum(x[2:])<=k]
    tests = [js for js in power((0,1)) if len(js)<=k]
    rows = [(signature(f,sparse,tests),signature(f,words,tests)) for f in families]
    for (a,b),(c,d) in combinations(rows,2):
        assert (a==c)==(b==d)
        checked+=1
print("weighted route comparisons",checked)

for k in range(1,8):
    words = list(product(range(2),repeat=k))
    for x in words:
        a,b = (Counter(tuple(t&u for t,u in zip(x,y,strict=True))
                       for y in words if (k-sum(y))%2==i) for i in (0,1))
        assert (a==b)==(0 in x)
        if all(x):
            assert a[x]==1 and b[x]==0
print("parity controls through width 7")
