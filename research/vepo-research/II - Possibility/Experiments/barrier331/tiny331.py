from bounds331 import *
from itertools import combinations
from random import Random
def check(V,C):
    L={i:{i}for i in V}
    good=[frozenset(i for i in V if j>>(i-1)&1)for j in range(1<<len(V))]
    good=[r for r in good if all(any((abs(i)in r)==(i>0)for i in c)for c in C)]
    def dp(rows):
        d={}
        for X in rows:
            d[X]=min((max(len(X^Y),v)for Y,v in d.items()if Y<X or Y>X),default=0)
        return d
    a=dp(good);b=dp(good[::-1])
    for X in good:
        m,n=lower(X,V,C,L)
        assert m[0]<=a[X] and n[0]<=b[X]
    return len(good),a[frozenset(V)]
r=Random(331);count=0
for j in range(100):
    V=set(range(1,4+j%5));C=set()
    for _ in range(j%14):
        L=r.sample(sorted(V),r.randint(2,len(V)))
        q=r.randint(1,len(L)-1)
        C.add(tuple(sorted([-i for i in L[:q]]+L[q:])))
    count+=check(V,C)[0]
print("targets",count)
for k in range(2,8):
    V=set(range(1,k+2));C={(-i,a,b)for i in V for a,b in combinations(V-{i},2)}
    count,z=check(V,C)
    assert z==k and required(V,C,{i:{i}for i in V},False)[0]==1
    print("gap",k,count,z)
