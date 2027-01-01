from merge415 import *
from itertools import combinations
r=Random(415)
L=Lim()
for _ in range(50):
    a=[r.randrange(10) for _ in range(r.randint(2,6))]
    b=[r.randrange(10) for _ in range(r.randint(2,6))]
    c=conv(a,b,L)
    peak,total,p=grid(a,b,c,L)
    assert peak==min(max(a[s:=sum(i<k for i in subset)]+b[k-s]-c[k] for k in range(len(c))) for subset in combinations(range(len(c)-1),len(a)-1))
print("passed",dict(L))
