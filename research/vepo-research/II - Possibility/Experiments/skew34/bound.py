from itertools import combinations,product
from math import comb,prod
from fractions import Fraction
from collections import Counter
from functools import cache

words=pairs=tests=0
def first(a):
    global words
    result=Counter()
    for w in product(range(4),repeat=a):
        words+=1
        result[15-sum(1<<i for i in set(w))]+=1
    return result

@cache
def hits(q,b):
    c=[0]*16
    for x in range(min(q[0],b)+1):
        for y in range(min(q[1],b-x)+1):
            for z in range(min(q[2],b-x-y)+1):
                r=b-x-y-z
                if r>q[3]: continue
                a=x,y,z,r
                mask=sum(1<<i for i,k in enumerate(a) if k)
                c[mask]+=prod(comb(n,k) for n,k in zip(q,a))
    assert sum(c)==comb(sum(q),b)
    return [sum(w for x,w in enumerate(c) if not u&~x) for u in range(16)]

def check():
    global words
    for q in [(1,1,1,1),(1,3,2,2),(4,1,0,3)]:
        ds=[i for i,n in enumerate(q) for _ in range(n)]
        for b in range(len(ds)+1):
            counts=[0]*16
            for w in combinations(ds,b):
                words+=1
                for u in range(16):
                    counts[u]+=all(i in w for i in range(4) if u>>i&1)
            assert hits(q,b)==counts

def bound(n,a):
    global pairs,tests
    b=8-a
    w=first(a)
    vectors={}
    for i,j,k in combinations(range(n+3),3):
        q=i,j-i-1,k-j-1,n+2-k
        v=hits(q,b)
        vectors[q]=[v[u]*r for u,r in w.items()]
    best=-1
    start=pairs
    for q,x in vectors.items():
        if tuple(sorted(q))!=q: continue
        for r,y in vectors.items():
            pairs+=1
            tests+=len(w)
            if pairs>400000 or tests>8000000: raise OverflowError
            z=sum(l if l>m else m for l,m in zip(x,y))
            if z>best:
                best=z
                pair=q,r
    value=Fraction(best,4**a*comb(n,b))
    print(n,a,pairs-start,value,float(value),pair)
    return value
check()
for a in range(9): bound(11,a)
bound(14,2)
bound(14,3)
bound(20,2)
print('costs',pairs,tests,words)
assert words<=100000
