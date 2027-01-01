from itertools import combinations
from math import comb
from random import Random
seed=638
rng=Random(seed)
tests=[(2,30),(3,5),(4,1)]
units=30000+sum(k*(comb(7*k,4)+comb(7*k,2))*t for k,t in tests)+sum((2*d+1)*2*(8*d+1)**2 for d in (3,5,7,9))+35*128
assert units<=800000,units
def ok(r,w):
    s=(w&r).bit_count()
    t=(w&~r).bit_count()
    return (s and t<=1) or (s<3 and t>=3) or (t and not s) or (t<4 and s==3)
# K_(3,4), mask r marks the 3 vertices of degree 4
orders=[sum(1<<i for i in t) for t in combinations(range(7),3)]
assert all(any(ok(r,w) for r in orders) for w in range(1,127))
def distinguishes(schedule):
    k=len(schedule)
    for h in (2,4):
        for cuts in combinations(range(7*k),h):
            mask=0
            for j in cuts:mask^=(1<<j)-1
            for i,r in enumerate(schedule):
                w=sum(((mask>>(i+k*j))&1)<<j for j in range(7))
                if ok(r,w):break
            else:return False
    return True
for k,t in tests:
    count=0
    for _ in range(t):
        schedule=rng.choices(orders,k=k)
        if distinguishes(schedule):
            if not count:print("schedule",schedule)
            count+=1
    print("seed trials",k,t,count)
def extension(d,n):
    m=(n*d*(d+1)+2*d)//(2*d+1)
    a,q=divmod(m,d)
    h=n-a
    adj=[0]*n
    def link(i,j):
        assert i!=j and not adj[i]>>j&1
        adj[i]|=1<<j
        adj[j]|=1<<i
    for t in range(a*d):link(t//d,a+t%h)
    for j in range(q):link(n-1-2*j,n-2-2*j)
    assert sum(x.bit_count() for x in adj)==2*m
    for i,row in enumerate(adj):
        assert row.bit_count()>=d
        if row.bit_count()==d:
            for j in range(n):
                if row>>j&1:assert adj[j].bit_count()>d
for d in (3,5,7,9):
    for n in range(6*d,8*d+1):extension(d,n)
print("units",units)
