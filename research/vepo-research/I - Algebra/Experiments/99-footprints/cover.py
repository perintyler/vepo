from footprints import Footprints
from itertools import combinations
from random import Random
from collections import Counter
C=Counter()
def check(n,H,k):
    b=n
    N=k*b+1
    size=next((i for i in range(len(H)+1) if any(len(set().union(*x))==n for x in combinations(H,i))),n+1)
    g=Footprints([0]*N,H,b)
    # Avoid useless permutations of equal pending slots for this finite check.
    ok=g.viable(range(n),range(n,N))
    assert ok==(size>k)
    C.update(cases=1,viable=ok)
    C.update(g.work)
for n in range(1,4):
    edges=[e for k in range(1,n+1) for e in combinations(range(n),k)]
    for mask in range(1<<len(edges)):
        H=[e for i,e in enumerate(edges) if mask>>i&1]
        for k in range(1,n+1):check(n,H,k)
print(C)
