from math import comb
from itertools import combinations
from fractions import Fraction as F

cost=0
for k,t in [(3,3),(4,5),(5,5),(6,5)]:
    core=(1<<(k-2))-1
    n=k-2+t
    tests=[core | (1<<a) | (1<<b) for a,b in combinations(range(k-2,n),2)]
    cost+=(1<<n)*(len(tests)+2)+len(tests)*(1<<k)
    assert cost<70000
    h=(t+1)//2
    law={}
    for x in range(1<<n):
        c=(x>>(k-2)).bit_count()
        if c not in (0,h):
            continue
        law[x]=F(1 if c==0 else t,(core+1)*(t+1)*comb(t,c))
    assert sum(law.values())==1
    for mask in tests:
        counts={}
        for x,p in law.items():
            counts[x&mask]=counts.get(x&mask,0)+p
        assert len(counts)==2**k and set(counts.values())=={F(1,2**k)}
    assert sum(w*int(x&core==0)*(1-2*F((x>>(k-2)).bit_count(),t+1))**2
               for x,w in law.items())==law[0]==F(1,(core+1)*(t+1))
    print(k,t,len(tests),law[0],'disjoint',F(1,1<<k))
print('charged',cost)
