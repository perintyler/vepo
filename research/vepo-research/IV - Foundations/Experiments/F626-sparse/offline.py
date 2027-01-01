from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb
from collections import defaultdict
from anchor_audit import request,verify
n,f,k=9,2,5
units=378*(649+80+sum(comb(9-b,5-b)+10 for b in range(6)))+50000
assert units<=800000
h=tuple(f"{i:064x}" for i in range(n))
anchors=tuple(range(k))
y=dict(zip(h,[int(i>=4) for i in range(n)]))
edges=list(combinations(range(n),2))
matchings=[(a,b) for a,b in combinations(edges,2) if len(set(a+b))==4]
assert len(matchings)==378
q=request(h,anchors)
wins=0
for a,b in matchings:
    flipped={(h[i],h[j]) for i,j in (a,b)}
    answers=tuple(int(y[i]^y[j]^((i,j) in flipped)) for i,j in q)
    r=verify(h,anchors,answers,labels=1,faults=2,max_work=649)
    assert r.status==("complete" if max(a+b)<k else "open")
    wins+=r.status=="complete"
print("fixed",wins)
results=[]
for t in range(k+1):
    classes=defaultdict(list)
    for m in matchings:
        classes[tuple(e for e in m if e[0]<t)].append(set(m[0]+m[1])-set(range(t)))
    best=sum(max(sum(need<=set(last) for need in group)
                 for last in combinations(range(t,n),k-t)) for group in classes.values())
    results.append(best)
    expected=Q()
    for a in range(f+1):
        for s in range(f-a+1):
            misses=t-2*a-s
            if not 0<=misses<=n-2*f or s>k-t:continue
            p=Q(comb(f,a)*comb(f-a,s)*2**s*comb(n-2*f,misses),comb(n,t))
            expected+=p*Q(comb(k-t-s,2*(f-a-s)),comb(n-t-s,2*(f-a-s)))
    assert expected*378==best
print("two batches",results)
@cache
def success(N,m,r):
    if r<0:return Q()
    if not m:return Q(1)
    ans=Q(2*m,N)*success(N-2,m-1,r)
    if N>2*m:ans+=Q(N-2*m,N)*success(N-1,m,r-1)
    return ans
def formula(n,f,k):
    # Inclusion-exclusion: j specified edges have both endpoints after
    # the (k-2f+1)-st isolated vertex in a random order.
    z=n-2*f
    return sum((-1)**j*comb(f,j)*Q(comb(z,k-2*f+1),comb(z+2*j,k-2*f+1)) for j in range(f+1))
for i in range(6,26):
    for j in range(1,(i-3)//3+1):
        for b in range(2*j+1,i-j-1):
            assert formula(i,j,b)==success(i,j,b-2*j)
print("adaptive",378*success(n,f,k-2*f),"units",units)
assert max(results)<378*success(n,f,k-2*f)
