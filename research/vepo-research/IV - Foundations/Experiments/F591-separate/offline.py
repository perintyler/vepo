from itertools import product,combinations
from fractions import Fraction as F
def split(p,b):
    m=len(p)
    v=[1]*m
    D=set()
    for i in range(m-1,-1,-1):
        if v[i]>b:
            D.add(i)
            v[i]=0
        if i:v[p[i]]+=v[i]
    a=len(D)
    # add branch points via least common ancestors
    def path(i):
        while i:
            yield i
            i=p[i]
        yield 0
    for i,j in combinations(sorted(D),2):
        D.add(max(set(path(i))&set(path(j))))
    assert len(D)<=2*a and a*(b+1)<=m
    cells={}
    for i in range(m):
        if i in D:continue
        j=i
        while j and p[j] not in D:j=p[j]
        cells.setdefault(j,set()).add(i)
    for c in cells.values():
        boundary={d for d in D for i in c if p[d]==i or p[i]==d}
        assert len(c)<=b and len(boundary)<=2
        yield c,boundary
def verify(p):
    m=len(p)
    for b in range(1,m+1):
        cells=list(split(p,b))
        D=set(range(m)).difference(*[s for s,r in cells])
        for mask in range(1,1<<m):
            x={i for i in range(m) if mask>>i&1}
            if sum(i==0 or p[i] not in x for i in x)!=1:continue
            hits=[s for s,r in cells if s&x and not r&x]
            assert len(hits)==int(not D&x) and all(x<=s for s in hits)
units=24*5*32*40+120*6*24+64*32*24
assert units<=750000
for p in product(*(range(i) for i in range(1,5))):verify((0,)+p)
for i in range(64):
    edges=[(u,v) for j,(u,v) in enumerate(combinations(range(1,5),2)) if i>>j&1]
    m=5
    t=F(1,4*m*m)
    probs={1<<v:(F(1,m)-t)/5 for v in range(1,m)}
    probs.update({1|(1<<a)|(1<<b):2*t/5 for a,b in edges})
    probs[0]=1-sum(probs.values())
    def price(S):return F(S.bit_count(),m)+5*sum(v for R,v in probs.items() if not S&R)
    vals=[price(S) for S in range(32)]
    vc=[S for S in range(0,32,2) if all(S>>a&1 or S>>b&1 for a,b in edges)]
    assert {S for S in range(32) if vals[S]==min(vals)}=={S for S in vc if S.bit_count()==min(map(int.bit_count,vc))}
print("24 ordered rooted trees, 64 star inversions, units",units)
