from itertools import combinations
from math import comb
cases=[(n,k) for n in range(5,11) for k in (5,7,9) if k<=n]
units=15000+sum(comb(n,k)*(1<<n) for n,k in cases)
assert units<=750000,units
for n,k in cases:
    peak=0
    for contacts in combinations(range(n),k):
        arcs=[((1<<(b-a+1))-1)<<a for a,b in zip(contacts,contacts[1:])]
        assert all(x.bit_count()+1<n for x in arcs)
        for marks in range(1<<n):
            if marks.bit_count()>k:continue
            chosen=min((x&marks).bit_count() for x in arcs)
            peak=max(peak,chosen)
            assert chosen<=2
    print(n,k,peak)
print("units",units)
