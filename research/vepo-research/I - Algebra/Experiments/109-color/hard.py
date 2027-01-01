from opaque import Colors
from itertools import combinations
from collections import Counter
C=Counter()
for n in range(1,6):
    pairs=list(combinations(range(n),2))
    for m in range(1<<len(pairs)):
        edges=[e for i,e in enumerate(pairs) if m>>i&1]
        alpha=max(s.bit_count() for s in range(1<<n) if all(not(s>>i & s>>j & 1) for i,j in edges))
        for k in range(1,n+1):
            c=max(1,2*k-1-n)
            t=c-(2*k-1-n)
            a=Colors([0]*(n+t+c),[],edges+list(combinations(range(n+t,n+t+c),2)))
            assert bool(a.needed())==(alpha>=k)
            C.update(cases=1,unsafe=bool(a.needed()))
print(C)
