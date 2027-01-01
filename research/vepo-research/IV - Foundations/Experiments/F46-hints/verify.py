from itertools import product, combinations
from collections import Counter
from math import comb
if not __debug__:raise RuntimeError
counts=Counter(prior=129000)
def tick(k,n=1):
    if counts.total()+n>190000:raise RuntimeError(counts)
    counts[k]+=n

cube=[sum(1<<x for x in range(8) if x&m==v) for m in range(8) for v in range(8) if v&m==v]
even=sum(1<<i for i in (0,3,5,6))
def parts(rem,k):
    tick("state")
    if not k:
        if not rem:yield ()
        return
    for c in cube:
        if c&(rem&-rem) and c&rem==c:
            for tail in parts(c^rem,k-1):
                yield (c,)+tail
for k in (3,4):
    hist=Counter()
    for p in parts(255,k):
        tick("partition")
        seen={c for c in p if c&even}
        assert len(seen)>=3 and (len(seen)==3 and sum(seen)==255)==(k==3)
        covered={c for c in p if c&129}
        assert len(covered)==2
        leftover=255-sum(covered)
        points=[x for x in range(8) if leftover>>x&1]
        if k==4:
            if leftover in cube:pair=(min(points),max(points))
            else:
                pair=next((x,y) for x,y in combinations(points,2)
                          if any((z^x)&(z^y)==0 and z not in points for z in range(8)))
            assert len({c for c in p for x in pair if c>>x&1})==2
        hist[4-len(seen)]+=1
    print("probe",k,hist)

for w,d in product(range(100),range(1,100)):
    tick("bound")
    assert comb(w+d,w)>=comb(w+d-1,w)+(comb(w+d-2,w-1) if w else 0)

for d in range(1,8):
    vectors=[sum(((1<<(d+1))-1)<<(j*(d+1)) for j in range(d) if x>>j&1)
             for x in range(1<<d)]
    assert len({tuple(v>>(j*(d+1))&1 for j in range(d)) for v in vectors})==len(vectors)
    for x,y in combinations(vectors,2):
        tick("pair")
        z=x|y
        assert max((z^x).bit_count(),(z^y).bit_count())>d
    print("prior",d,d*(d+1),len(vectors),1)

# Distinct row sets of ≤3 rows and all 4-row sets on four columns.
for q in range(1,5):
    for rows in combinations(range(16),q):
        tick("matrix")
        assert any(len({x&((1<<i)|(1<<j)) for x in rows})<4 for i,j in combinations(range(4),2))
print(counts,counts.total())

