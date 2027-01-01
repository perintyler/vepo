from fractions import Fraction as F
from itertools import combinations_with_replacement as choose
from math import comb
from worker_capacity import worker_capacity
units=cases=paths=mixed=most=0
def charge(k):
    global units
    assert units+k<=900000
    units+=k
def test(w,r,enumerate_all=True):
    global cases,paths,mixed,most
    m=len(w)
    charge((1001 if m==34 else 151)+(comb(m+r-2,r-1) if enumerate_all else r*m*m))
    p=worker_capacity(w,r,pivot_limit=1000 if m==34 else 150)
    assert sum(p.prices)==1 and min(p.prices)>=0 and len(p.prices)==r
    assert sum(t for t,b in p.mixture)==1 and len(p.mixture)<=r
    assert p.order==tuple(sorted(range(m),key=lambda i:-w[i]))
    S=sum(w)
    def expense(i,j):
        return F((j-i)*sum(w[k] for k in p.order[i:]),S)
    def loads(b):
        i=0
        assert len(b)==r and min(b)>=0 and sum(b)==m-1
        for x in b:
            yield expense(i,i+x)
            i+=x
    U=[0]*r
    for t,b in p.mixture:
        assert t>0
        U=[u+t*a for u,a in zip(U,loads(b))]
    assert max(U)==p.peak
    if enumerate_all:
        for cuts in choose(range(m),r-1):
            b=tuple(y-x for x,y in zip((0,*cuts),(*cuts,m-1)))
            assert sum(x*y for x,y in zip(p.prices,loads(b)))>=p.peak
            paths+=1
    else:
        V={0:0}
        for y in p.prices:
            V={j:min(a+y*expense(i,j) for i,a in V.items() if i<=j) for j in range(m)}
        assert V[m-1]==p.peak
        print('large',m,r,p.pivots,len(p.mixture),round(float(p.peak),6))
    cases+=1
    most=max(most,p.pivots)
    mixed+=len(p.mixture)>1
for m in range(2,8):
    for w in choose(range(1,4),m):
        for r in range(1,7):test(w,r)
for m,r in [(12,7),(16,5),(25,8),(34,11)]:
    test((1,)*m,r,False)
    test(tuple(1<<i for i in range(m)),r,False)
print('settings paths mixed maximum pivots',cases,paths,mixed,most)
print('units with replay',2*units)
