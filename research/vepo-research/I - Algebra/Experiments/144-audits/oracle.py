from audits import Bundle, optimize, verify, lifetimes
from random import Random
from collections import Counter
from itertools import combinations
rng=Random(144)
stats=Counter()
for it in range(700):
    n=rng.randint(1,5)
    r=lifetimes([rng.sample('abcd',rng.randrange(5)) for i in range(n)])
    p=[rng.randrange(12) for i in range(n)]
    b=[]
    for j in range(n):
        for a in (0,1):
            x=frozenset(i for i,row in enumerate(r) if row[a]==j)
            for y in (x,frozenset(i for i in x if r[i][2] in 'ab'),x):
                if y and rng.randrange(2) and len(b)+n<12:
                    b.append(Bundle(('start','end')[a],j,y,rng.randrange(9)))
    z=optimize(r,p,b)
    assert verify(r,p,b,z)
    tests=[(c,{t for t,(i,j,k) in enumerate(r) if i<=s<=j}) for s,c in enumerate(p)]
    tests.extend((t.price,t.members) for t in b)
    def brute(left,hit,cost):
        stats['subsets']+=1
        if len(hit)==len(r):assert cost>=z.price
        for i in range(left,len(tests)):
            c,more=tests[i]
            brute(i+1,hit|more,cost+c)
    brute(0,set(),0)
    stats['models']+=1
    stats['mixed']+=bool(z.snapshots and z.bundles)
    stats['searches']+=z.searches
print(stats)
