from itertools import combinations
from collections import Counter
from math import comb
def layout(b,L,C):
    t=min(L,C)
    a=min(C,L-t)
    e=min(C,L-t-a)
    p=0
    ranges=[]
    for i in range(b):
        s=p
        p+=(a if i%2 else e) if i else 0
        p+=t
        ranges.append((s,p+((e if i%2 else a) if i<b-1 else 0)))
    return p+C,ranges
def cap(b,L,C):return layout(b,L,C)[0]
def legal(n,b,L,C,qs):
    assert all(0<=l<r<=n and r-l<=L for l,r in qs)
    return max(Counter(tuple(j for j,(l,r) in enumerate(qs) if l<=i<r) for i in range(n)).values())<=C
def pool(n,L):
    return [(l,r) for l in range(n) for r in range(l+1,min(l+L,n)+1)]
cases=[(b,L,C) for b in range(1,5) for L in range(1,5) for C in range(1,4) if cap(b,L,C)<=7]
units=100000+sum((n*b)*comb(len(pool(n,L)),b) for b,L,C in cases for n in (cap(b,L,C)+1,))
assert units<=750000,units
for b,L,C in cases:
    n,qs=layout(b,L,C)
    assert legal(n,b,L,C,qs)
    assert not any(legal(n+1,b,L,C,x) for x in combinations(pool(n+1,L),b))
for b in range(1,8):
    for L in range(1,11):
        for C in range(1,7):
            n,qs=layout(b,L,C)
            assert legal(n,b,L,C,qs)
            assert all(l<=r for l,r in qs)
    print(b,[cap(b,L,3) for L in range(1,11)])
print("one over infeasible",len(cases),"units",units)
