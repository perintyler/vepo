from itertools import combinations
from collections import defaultdict
from math import gcd
cost=0
def tick(n):
    global cost
    assert cost+n<=1000000
    cost+=n
def rank(R,C):
    tick(len(R)*len(C))
    basis={}
    for x in R:
        row=[K[x|y] for y in C]
        for j in range(len(row)):
            if row[j]==0:continue
            if j not in basis:
                basis[j]=row
                break
            v=basis[j]
            g=gcd(row[j],v[j])
            row=[a*(v[j]//g)-b*(row[j]//g) for a,b in zip(row,v)]
    return len(basis)
def inspect(D):
    B=[x for x in range(D) if x&D==x]
    base=len(B)
    assert rank(B,B)==base
    full=list(range(len(K)))
    a=K.copy()
    for j in range(n):
        for x in full:
            if not x>>j&1:a[x]-=a[x|1<<j]
    r=sum(bool(v) for v in a)
    s=r-base
    groups=defaultdict(dict)
    for x in full:
        if not K[x]:continue
        groups[tuple(K[x|y] for y in B)][tuple(K[x|y] for y in full)]=x
    maxfiber=maxtwin=0
    reps=[x for g in groups.values() for x in g.values()]
    for g in groups.values():
        F=list(g.values())
        size=len(F)
        R=sorted(set(B)|set(F))
        h=rank(R,R)-base
        t=rank(R,reps)-base-h
        assert t>=0 and h+2*t<=s
        twins=defaultdict(int)
        for x in F:twins[tuple(K[x|y] for y in F)]+=1
        assert max(twins.values())<=2**t
        maxtwin=max(maxtwin,max(twins.values()))
        maxfiber=max(maxfiber,size)
    return s,maxfiber,maxtwin,len(groups)+1,len(reps)+1
def families(n,a=0,F=()):
    if F:yield F
    for j in range(a,1<<n):
        if all(i&j not in (i,j) for i in F):
            yield from families(n,j+1,F+(j,))
n=4
cases=0
stats={}
for F in families(n):
    K=[int(any(x&f==x for f in F)) for x in range(1<<n)]
    for D in range(1<<n):
        if D.bit_count()<2 or K[D] or not all(K[D^1<<i] for i in range(n) if D>>i&1):continue
        tick(1)
        s,g,t,_,_=inspect(D)
        stat=stats.setdefault(D.bit_count(),[0,0])
        stat[:]=max(stat[0],g),max(stat[1],t)
        cases+=1
print(cases,stats,cost,flush=True)
for d,k in [(2,2),(3,1),(3,2),(4,1),(3,3)]:
    n=d+2*k
    D=(1<<d)-1
    C=(1<<(d+k))-1
    F=[C^(1<<i) for i in range(d)]
    F.extend((C^1^(1<<(d+i)))|(1<<(d+k+i)) for i in range(k))
    K=[int(any(x&f==x for f in F)) for x in range(1<<n)]
    s,g,t,l,c=inspect(D)
    assert (s,g,t)==(2*k,2**k+k,2**k),(d,k,s,g,t)
    assert c==2**(d-1)*(2**k+1)+k
    print(d,k,s,g,t,l,c,cost)
