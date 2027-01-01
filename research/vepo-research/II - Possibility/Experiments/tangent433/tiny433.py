from tangent433 import *
from itertools import product
from random import Random
r=Random(433)
W=Work()
L=Work()
for _ in range(25):
    n=4
    words=list(map(bytes,product(b"ab",repeat=n)))
    a,b=[set(r.sample(words,r.randint(1,5))) for _ in range(2)]
    A,B=[Counter({s:r.randint(1,20) for s in words if r.randrange(2)}) for _ in range(2)]
    t=Param(n,a,b,A,B,L)
    rows=endpoints({n:t},L)[0]
    costs=[[] for x in rows]
    for x in subsets(t.opt):
        h=t.value(t.old^x)
        j=x.bit_count()
        costs[j].append((h[0][0]-rows[j][0],h[-1][1]-rows[j][1]))
    oracle=encoded({n:t},*map(list,zip(*rows)),W)
    def tested(q):
        z=oracle(q)
        for f,v in zip(z,costs,strict=True):
            assert f==min(v,key=lambda x:(x[0]+q*(x[1]-x[0]),x))
        return z
    ans,lines=maximize(tested,len(rows),50)
    assert ans[0]==max(upper(C)[0] for C in costs)
print(dict(L),dict(W))
assert upper([(0,4),(4,0)])[0]==2 and min(max(x) for x in [(0,4),(4,0)])==4
