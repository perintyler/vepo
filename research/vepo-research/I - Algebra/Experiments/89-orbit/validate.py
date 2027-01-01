from orbit import partition
from itertools import combinations
from random import Random
from collections import Counter
rng=Random(891)
w=Counter()
def compare(n,g):
    v=partition(n,g,work=w)
    labels=list(range(n))
    for a,b,d in g:
        for j in range(d):
            x,y=labels[a+j],labels[b+j]
            if x!=y:labels=[x if h==y else h for h in labels]
    out=[v.label(i) for i in range(n)]
    assert set(out)==set(range(v.classes))
    assert len(set(labels))==len(set(zip(labels,out)))==v.classes,(n,g,v,labels,out)
    w['positions']+=n
for n in range(8):
    G=[(x,y,d) for y in range(n) for x in range(y) for d in range(1,n-y+1)]
    for k in range(4):
        for g in combinations(G,k):compare(n,g)
print(w)
for _ in range(9500):
    n=rng.randint(1,65)
    g=[]
    for j in range(rng.randint(1,22)):
        x=rng.randrange(n)
        y=rng.randrange(n)
        g.append((x,y,rng.randrange(1,n-max(x,y)+1)))
    compare(n,g)
print(w)
for shift in (1,11,2**110,2**110+1):
    n=2**200+1
    v=partition(n,[(0,shift,n-shift)])
    assert v.classes==shift
    assert all(v.label(i)==i%shift for i in [0,shift,shift+1,n-1])
    for b in [2**111+2,12]:
        from math import gcd
        v=partition(n,[(0,shift,n-shift),(0,b,n-b)])
        assert v.classes==gcd(shift,b)
print('huge',12)
