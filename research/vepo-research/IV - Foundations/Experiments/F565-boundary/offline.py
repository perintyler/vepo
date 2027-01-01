from itertools import product
from functools import cache
from math import comb
# exhaustive marked incidences per queried index, including both purchases
units=sum(4**n*(n+1)*3 for n in range(1,8))+20000+24*sum(4**n for n in range(1,6))*4
assert units<=750000
@cache
def game(n,r):
    if not n:return 0
    if r==1:return n
    best=n
    for q in product(range(4),repeat=n): # 0, A, B, both
        parts={}
        for k in range(n+1):
            sig=tuple(q[i]&(1 if i<k else 2) for i in range(n))
            parts[sig]=parts.get(sig,0)+1
        best=min(best,max(sum(bool(x) for x in sig)+game(size-1,r-1)
                          for sig,size in parts.items()))
    return best
def ball(r,c):
    return sum(2**i*comb(r-1,i)*comb(c+1,i+1) for i in range(min(r-1,c)+1))
for r in range(1,5):
    v=[]
    for n in range(1,8):
        c=game(n,r)
        assert ball(r,c-1)<n+1<=ball(r,c)
        v.append(c)
    print(r,v,[ball(r,c) for c in range(5)])
print("units",units)
def codes(r,c,p=()):
    if r==1:
        for i in range(c+1):yield p+(i,)
    else:
        for i in range(-c,c+1):yield from codes(r-1,c-abs(i),p+(i,))
def check(n,r,c):
    points=list(codes(r,c))[:n+1]
    assert len(points)==n+1
    def zeros(k):
        return {(i,int(i<=k)) for i in range(1,n+1)}
    sites=zeros(0)|zeros(n)
    centers=[sites-zeros(k) for k in range(n+1)]
    for data in product((0,1),repeat=2*n):
        marked={s for s,t in zip(sorted(sites),data) if t}
        positive=any(i>=j and s==0 and t==1 for i,s in marked for j,t in marked)
        if not positive and marked not in centers:continue
        seen=set()
        live=list(range(n+1))
        for j in range(r):
            if not live:break
            if j<r-1:
                todo={(k,int(points[k][j]<=0)) for k in live[1:] if points[k-1][j]!=points[k][j]}
            else:
                todo=set.union(*(zeros(k) for k in live))
            seen.update(todo)
            live=[k for k in live if not (centers[k]^marked)&seen]
        assert len(seen)<=n+c and positive==(not live)
        if live:assert len(live)==1 and zeros(live[0])<=seen
for n in range(1,6):
    for r in range(1,5):check(n,r,game(n,r))
print("promised transcripts passed")
