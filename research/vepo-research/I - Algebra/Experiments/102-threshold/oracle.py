from threshold import Threshold
from single import Single
from itertools import combinations,product
from collections import Counter
from random import Random
from math import inf
C=Counter()
rng=Random(102)
def check(ranks,H,b,sets):
    g=Threshold(ranks,H,b)
    n=len(ranks)
    R=len(g.cuts)-1
    plain=Single(list(ranks)+list(g.cuts[:-1]),H,b,factor=False)
    rest=[Single(list(ranks)+list(g.cuts[:-1])+[t],H,b,factor=False) for t in g.cuts[:-1]]
    C.update(systems=1)
    for f in sets:
        m=g.fixed(f)
        assert g.locations(f)==plain.locations(f).intersection(range(n))
        for j,t in enumerate(g.cuts):
            want=plain.locations(f) if t==inf else rest[j].locations([*f,n+R])
            expect={i for i in want if i<n}
            got=g.at(f,t)
            assert got==expect,(ranks,H,f,t,got,expect,m)
            q=min([v-n for v in want if n<=v<n+R]+[R])
            assert ((1|(m<<1))&((1<<(j+1))-1)).bit_length()-1==q,(f,t,q,m)
            C.update(rows_checked=1,positions=n-len(f),nonfixed=q<j)
        C.update(configs=1)
    C.update(g.work)
    C.update(plain=plain.work['states'])
E=[(0,1),(2,3),(2,4)]
for ranks in product(range(3),repeat=5):
    for mask in range(8):
        check(ranks,[e for i,e in enumerate(E) if mask>>i&1],2,[[i for i in range(5) if s>>i&1] for s in range(32)])
print(C,flush=True)
for _ in range(150):
    n=rng.randint(4,9)
    b=rng.randint(1,4)
    H=[rng.sample(range(n),rng.randint(1,b)) for _ in range(rng.randint(1,10))]
    check([rng.randrange(-2,3) for _ in range(n)],H,b,[rng.sample(range(n),rng.randint(0,n)) for _ in range(20)])
print(C)
