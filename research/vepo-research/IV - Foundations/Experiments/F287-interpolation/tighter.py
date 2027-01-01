from interpolation import interpolate
from itertools import product
from random import Random
rng=Random(287)
sizes=[(7,2),(6,3),(5,4),(6,4)]
# Each small config uses all words and masks for one sorted permutation
# of the lengths, then at most one adapter call per distinct panel and w.
counts=[1568,1790,308,2536]
bound=sum(m**n*(1+2**(n-1))+c*(n+1-m)*(1+n*(1+(n-1).bit_length())) for (n,m),c in zip(sizes,counts))
# F285 verified feasible panels never enter certificate search.
accepted=[6144,4098,360,3676]
bound-=sum(y*n*(n-1).bit_length() for (n,m),y in zip(sizes,accepted))
print('bound',bound,flush=True)
assert bound+20000<=750000
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
def valid(z,m,w):
    return all(len(set(z[t:t+w]))==m for t in range(len(z)-w+1))
def path(z,m):
    p=[0]*m
    out=[tuple(p)]
    for i in z:
        p[i]+=1
        out.append(tuple(p))
    return tuple(out)
def test(P,w,yes):
    L=P[-1]
    n=sum(L)
    m=len(L)
    rows=list(P[1:-1])
    rng.shuffle(rows)
    charge(1+n*(1+(len(rows).bit_length() if not yes else 0)))
    result=interpolate(L,w,tuple(rows))
    if yes:
        assert result.conflict is None
        z=result.word
        assert len(z)==n and valid(z,m,w) and set(P)<=set(path(z,m))
    else:
        assert result.word is None
        x,y=result.conflict
        assert x in P and y in P and sum(x)<sum(y)
        q,r=divmod(sum(y)-sum(x),w)
        v=[b-a for a,b in zip(x,y)]
        assert min(v)<q or v.count(q)>w-r
for (n,m),c in zip(sizes,counts):
    panels={}
    for z in product(range(m),repeat=n):
        charge(1)
        A=path(z,m)
        if A[-1][-1]==0 or A[-1]!=tuple(sorted(A[-1],reverse=True)):continue
        low=next(w for w in range(m,n+1) if valid(z,m,w))
        for mask in range(1<<(n-1)):
            charge(1)
            P=A[:1]+tuple(A[i] for i in range(1,n) if mask>>(i-1)&1)+A[-1:]
            panels[P]=min(panels.get(P,n),low)
    assert len(panels)==c
    assert sum(n-low+1 for low in panels.values())==accepted[sizes.index((n,m))]
    for P,low in panels.items():
        for w in range(m,n+1):test(P,w,w>=low)
    print(n,m,c,units,flush=True)
for m in (1,3,19,91):
    Z=list(range(m))*40
    A=path(Z,m)
    test(A[::m*10],m,True)
    print('long',m,units)
