from budget163 import *
from math import comb
from itertools import product
from reverse162 import split
for d,N in [(3,12),(4,8)]:
    for tol in (1,2,3):
        s=2*tol+1
        pts=[t for t in product(range(0,N+1,s),repeat=d-1) if sum(t)<=N]
        assert len(pts)==comb(N//s+d-1,d-1)
        assert all(max(abs(a-b) for a,b in zip(x,y))>2*tol for x,y in combinations(pts,2))
        for t in pts:
            for x in t:
                heavy=(2*N+x,2*N-x)
                first=heavy[0]+sum(a for a,b in split(2*N,N-x) if b)
                assert first==3*N and sum(heavy)==4*N
        print(d,N,tol,len(pts))
