"""Projection tests and concrete one-addition witnesses, exhaustive on two bits."""
from itertools import product, combinations
from collections import Counter

points = tuple(product(range(2),repeat=2))
menus = [tuple(p for i,p in enumerate(points) if mask>>i&1) for mask in range(1,16)]


def key(menu):
    return tuple(frozenset(x[i] for x in menu) for i in range(2))


def output(menu,f):
    return frozenset().union(*(f[x] for x in menu))


def preserve(f):
    seen = {}
    for menu in menus:
        if seen.setdefault(key(menu),output(menu,f))!=output(menu,f):
            return False
    return True


def local(f):
    for x in points:
        for bit in f[x]:
            absent = tuple(y for y in points if bit not in f[y])
            if any(all(x[i]!=y[i] for y in absent) for i in range(2)):
                continue
            assert absent and key(absent)==key(absent+(x,))
            assert output(absent,f)!=output(absent+(x,),f)
            return False
    return True


if not __debug__:
    raise SystemExit("enable assertions")
counts = Counter()
for rows in product([(),(0,),(1,),(0,1)],repeat=4):
    f = dict(zip(points,rows,strict=True))
    ok = preserve(f)
    assert local(f)==ok
    counts[ok]+=1
    if all(len(r)==1 for r in rows) and ok:
        counts["deterministic"]+=1
assert counts["deterministic"]==6
print("relations",counts)

routes = tuple(product(range(4),repeat=2))
forwards,backwards = {},{}
for n in (1,2):
    for family in combinations(routes,n):
        form=[]
        for j in range(2):
            row={r[j] for r in family}
            form.append(tuple(sorted((0,1) if {0,1}<=row else row)))
        form=tuple(form)
        signature=tuple(key([tuple((0,1,*x)[j] for j in r) for r in family]) for x in points)
        assert forwards.setdefault(form,signature)==signature
        assert backwards.setdefault(signature,form)==form
print("one or two alternatives",len(forwards),"forms")

# Sharing one external choice changes the observable set of pairs.
left = (0,1)
right = (1,0)
assert set(left)==set(right)
assert set(zip(left,left))!=set(zip(left,right))
assert set(product(left,left))==set(product(left,right))
print("shared tuples",sorted(zip(left,left)),sorted(zip(left,right)))

# Three named choices, all binary tags, all ordered pairs of two-bit output tables.
from functools import cache

@cache
def tagged(f,k):
    def view(c,js):
        return frozenset(tuple((b,*r)[i] for i in js) for b,r in zip(c,f,strict=True))
    return tuple(view(c,js) for c in product(range(2),repeat=3)
                 for m in range(k+1) for js in combinations(range(3),m))

cases = Counter()
for f,g in product(product(points,repeat=3),repeat=2):
    assert (tagged(f,1)==tagged(g,1))==(key(f)==key(g))
    assert (tagged(f,2)==tagged(g,2))==(f==g)
    cases[key(f)==key(g),f==g]+=1
print("tagged comparisons",cases)
