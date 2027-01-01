from itertools import combinations
from math import comb,ceil
from random import Random
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
for N in (6,9,12,18,24):
    rng=Random(425+N)
    U=range(N)
    trials=[[rng.randrange(3) for i in U] for t in range(4)]
    misses=sum(all(len({trial[i] for i in w})<3 for trial in trials) for w in combinations(U,3))
    assert misses
    for k in sorted({1,3,N//2,N-1}):
        tests={}
        for v in U:
            for side,items in enumerate((list(range(v)),list(range(v+1,N)))):
                tests[v,side]=[set(items[i:i+k]) for i in range(0,len(items),k)]
        incidence=sum(len(g) for groups in tests.values() for g in groups)
        assert incidence==N*(N-1)
        charge(incidence)
        for w in combinations(U,3):
            for a,v in enumerate(w):
                charge(2+sum(len(tests[v,b]) for b in range(2)))
                low,high=[any(group.intersection(w) for group in tests[v,side]) for side in range(2)]
                assert (int(low)+1-int(high))==a
        count=sum(map(len,tests.values()))
        assert count==2*sum(ceil(i/k) for i in U)
        print(N,k,count,incidence,misses)
print('including replay',2*units)
