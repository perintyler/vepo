from collections import Counter
from fractions import Fraction as F
from itertools import combinations
from math import comb,factorial
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def decode(x,g):
    c=x%3
    if x<3: return c,0
    others=set(g)-{x}
    A=any(y%3==c and y<x for y in others)
    if not A: return c,1
    B=any((y%3==c and y>x) or y%3==(c+2)%3 for y in others)
    return (c+(1 if B else 2))%3,2

def parts(s):
    charge(1)
    if not s:
        yield 0
        return
    for i,j in combinations(s[1:],2):
        g=(s[0],i,j)
        for v in parts(tuple(x for x in s[1:] if x!=i and x!=j)):
            charge(1)
            yield costs[g]+v

for m in (1,2,3,4,5,8,12,20):
    n=3*m
    costs={}
    totals=0
    for g in combinations(range(n),3):
        charge(6)
        lanes,queries=zip(*(decode(x,g) for x in g))
        assert sorted(lanes)==[0,1,2]
        assert sum(queries)==6-sum(x<3 for x in g)-len({x%3 for x in g})
        totals+=sum(queries)
        costs[g]=sum(queries)
    value=2*n-3-3*m*(1-F(comb(2*m,3),comb(n,3)))
    assert F(totals*m,comb(n,3))==value
    for a in range(n+1):
        for b in range(n-a+1):
            charge(1)
            assert sum(comb(n-i,3) for i in (a,b,n-a-b))>=3*comb(2*m,3)
    if m<=4:
        hist=Counter(parts(tuple(range(n))))
        assert hist.total()==factorial(n)//(6**m*factorial(m))
        assert F(sum(k*v for k,v in hist.items()),hist.total())==value
        assert max(hist)==5*m-3-2*(m%3!=0)
        print('hist',m,sorted(hist.items()))
    print(m,str(value),round(float(value/n),7))
print('charged incl replay',2*units)
