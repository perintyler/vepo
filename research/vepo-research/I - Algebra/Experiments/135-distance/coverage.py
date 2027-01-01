from distance import bound
from collections import Counter
from itertools import combinations
for p in [2,3]:
    m=4*p-2
    T=[x for x in range(1<<m) if x.bit_count()==2*p-1]
    counts=Counter()
    families=set()
    # Preference minus Hamming distance from the center on each side.
    # Best base score is exactly -2p by triangle inequality and
    # by taking one word equal to the center and flipping 2p bits.
    for center in range(1<<m):
        hits=tuple(t for t in T if (t^center).bit_count()<p)
        assert all((a^b).bit_count()!=2*p for a,b in combinations(hits,2))
        assert len(hits)<=bound(p)[1]
        assert center not in T or center in hits
        counts[len(hits)]+=1
        families.update(hits)
    assert len(families)==len(T)
    print(p,len(T),counts)
T=[x for x in range(64) if x.bit_count()==3]
for k in range(bound(2)[1],0,-1):
    if any(all((a^b).bit_count()!=4 for a,b in combinations(row,2)) for row in combinations(T,k)):
        print('exact independence number',k)
        break
