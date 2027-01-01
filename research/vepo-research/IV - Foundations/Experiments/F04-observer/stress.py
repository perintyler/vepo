"""End-to-end syntheses for all worlds with rainbow anchors on the 2 by 2 square."""
from policy import recover
from itertools import product
from collections import Counter
totals = Counter()
for endpoints in product(range(3),repeat=8):
    a,b=endpoints[:4],endpoints[4:]
    if set(a) & set(b):
        continue
    def oracle(u):
        h,p,c,r,i,j = u
        if h==2:
            labels = [0,i,b[2*c+j]]
        else:
            w = 3-a[2*h+p]-b[2*c+r]
            labels = [w,a[2*h+i],b[2*c+j]]
        return tuple(labels.count(z) for z in range(3))
    out,m,calls = recover(oracle)
    assert len(out)==96 and m==49 and calls<=28
    assert all(v==oracle(u) for u,v in out.items())
    totals[calls]+=1
print('rainbow anchors',sorted(totals.items()))
assert 28 in totals
