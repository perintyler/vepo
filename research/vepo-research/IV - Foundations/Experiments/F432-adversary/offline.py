from itertools import combinations,product
from collections import Counter
from random import Random
from math import factorial,log2,comb
from functools import cache
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

@cache
def cube(k,v):
    charge(1)
    if not v: return 1
    a=(v&-v).bit_length()-1
    count=0
    for j in range(k):
        charge(1)
        b=a^(1<<j)
        if v>>b&1: count+=cube(k,v^(1<<a)^(1<<b))
    return count
assert [cube(k,(1<<(1<<k))-1) for k in range(1,5)]==[1,2,9,272]
print('cube',cube.cache_info().currsize)

def observe(g,x):
    return {(x^y).bit_length()-1 for y in g if x!=y}

def binary(b,s):
    lo=0
    result=set()
    calls=0
    while lo<b:
        charge(1)
        calls+=1
        if not any(t>=lo for t in s): break
        hi=b-1
        while lo<hi:
            charge(1)
            mid=(hi+lo)//2
            calls+=1
            if any(lo<=t<=mid for t in s): hi=mid
            else: lo=mid+1
        result.add(lo)
        lo+=1
    assert result==s and calls<=1+len(s)*(1+(b-1).bit_length())
for b in (4,8,12,16):
    for size in range(1,5):
        for s in combinations(range(b),size):
            binary(b,set(s))

def cell(d,k):
    rng=Random(432)
    L=(d-1)*k
    size=d*k**(d-1)
    suffix=(size-1).bit_length()
    slots=[list(range(size)) for p in range(1<<L)]
    hist=[Counter() for _ in slots]
    for row in slots:
        charge(size)
        rng.shuffle(row)
    for offsets in product(range(k),repeat=d-1):
        pos=[L-1-i*k-j for i,j in enumerate(offsets)]
        for p in range(1<<L):
            charge(d*d+2*d)
            cells=[p^(1<<j) for j in pos]+[p]
            ids=[(a<<suffix)+slots[a].pop() for a in cells]
            for i,x in enumerate(ids):
                obs=tuple(sorted((j-suffix for j in observe(ids,x)),reverse=True))
                assert obs==tuple(pos[:i+1])
                hist[cells[i]][obs]+=1
    assert all(not r for r in slots)
    assert all(c==hist[0] for c in hist)
    count=factorial(size)
    for mult in hist[0].values(): count//=factorial(mult)
    print('cells',d,k,size,len(slots),len(hist[0]),round(log2(count)/size,5))
for d,k in [(2,4),(3,3),(4,2)]: cell(d,k)

def scan(b,s):
    result=set()
    calls=0
    for j in reversed(range(b)):
        charge(2)
        calls+=1
        if not any(t<=j for t in s): break
        calls+=1
        if j in s: result.add(j)
    assert result==s
    return calls
for n,d in [(16,2),(64,2),(128,2),(12,3),(24,3)]:
    b=(n-1).bit_length()
    cost=sum(scan(b,observe(g,x)) for g in combinations(range(n),d) for x in g)
    print('scan',n,d,cost,d*comb(n,d))
print('charged incl replay',units*2)
