from corridor330 import *
from random import Random
def check(V,C):
    w=Work();L={i:{i}for i in V}
    layers=[set(r)for r in reversed(components(arcs(V,C,w),w))]
    width=max(map(len,layers))
    cost=Counter()
    good=[{i for i in V if j>>(i-1)&1}for j in range(1<<len(V))]
    good=[r for r in good if all(any((abs(i)in r)==(i>0)for i in c)for c in C)]
    for target in good:
        done=set()
        for p in (target,V-target):
            for layer in layers:
                done|=p&layer
                assert done in good
    def dp(rows):
        d={}
        for X in rows:
            d[frozenset(X)]=min((max(len(X^Y),v)for Y,v in d.items()if Y<X or Y>X),default=0)
        return d
    a=dp(good);b=dp(good[::-1])
    need=max(max(a[k],b[k])for k in a)
    assert a[frozenset(V)]<=need<=width
    return a[frozenset(V)],need,width
r=Random(330);counts=Counter()
for j in range(125):
    V=set(range(1,4+j%5));C=set()
    for _ in range(j%14):
        L=r.sample(sorted(V),r.randint(2,len(V)))
        q=r.randint(1,len(L)-1)
        C.add(tuple(sorted([-i for i in L[:q]]+L[q:])))
    a,b,c=check(V,C)
    counts[a<b,b<c]+=1
print(counts)
for C in [[(-1,2),(-2,3),(-3,1)],[(-1,2,3),(-2,1,3),(-3,1,2)],[(-1,2,3),(-2,1,3)]]:
    print(C,check({1,2,3},C))
