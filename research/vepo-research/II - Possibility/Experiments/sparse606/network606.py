from sparse606 import *
from functools import reduce
from caller_rewards import maximize,CutWork
p,D,dag,b,Q,ix=read()
w=Work()
c,F=expand(dag,Q,w)
verify(dag,Q,c,F,w)
print('terms',dict(w))
B=sum(1<<D.index(j) for j in [238,240,747,367,1591,1601,1605,635,336,341])
r=[p.chunks[j][4]*p.a.total for j in D]
total=b+c
selected=0
flow=CutWork()
for S,J in factors(dag,Q):
    K={m:a for m,a in F.items() if m&S}
    assert all(m&~S==0 for m in K)
    best=None
    for x,G in slices(K,B&S,w):
        ids=set(bits(S&~B))
        terms={frozenset(bits(m)):a for m,a in G.items()}
        if ids:
            v,y=maximize(ids,terms,dict(enumerate(r)),set(),1,flow)
        else:v,y=0,set()
        price=sum(a for m,a in K.items() if m&x)-sum(r[i] for i in bits(x))
        case=price-v,x|sum(1<<i for i in y)
        if best is None or case<best:best=case
    total+=best[0]
    selected|=best[1]
    if B&S:print('component',S.bit_count(),(B&S).bit_count(),flow.subproblems,flow.arc_visits)
free=((1<<len(D))-1)^reduce(int.__or__,(S for S,F in factors(dag,Q)))
total-=sum(r[i] for i in bits(free))
selected|=free
s=Scalar(dag,Q,b,w)
v,x=s.choose(r,0)
assert v==total==b+direct(dag,Q,selected)-sum(r[i] for i in bits(selected))
print('verified',v/p.a.total,selected.bit_count(),x==selected,flow,dict(w))
