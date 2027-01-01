from math import gcd,comb
from collections import defaultdict
cost=0
def tick(n=1):
    global cost
    assert cost+n<=800000
    cost+=n
def rank(M):
    basis={}
    for row in set(M):
        r=list(row)
        for j in range(len(r)):
            if r[j]==0:continue
            if j not in basis:
                basis[j]=r
                break
            v=basis[j]
            g=gcd(r[j],v[j])
            r=[x*(v[j]//g)-y*(r[j]//g) for x,y in zip(r,v)]
    return len(basis)
def inspect(n,F):
    tick(4**n)
    size=1<<n
    b=[int(any(x&f==x for f in F)) for x in range(size)]
    a=b.copy()
    for j in range(n):
        for x in range(size):
            if not x>>j&1:a[x]-=a[x|1<<j]
    M=[tuple(b[x|y] for y in range(size)) for x in range(size)]
    c=len(set(M));r=rank(M)
    pos=[i for i,v in enumerate(a) if v>0]
    neg=[i for i,v in enumerate(a) if v<0]
    p=len(pos);q=len(neg)
    assert p+q==r
    def tr(x,S):return tuple(i for i in S if x&i==x)
    assert c==len({tr(x,F) for x in range(size)})==len({tr(x,pos) for x in range(size)})
    assert c<=min(2**p,2**q+p)
    if r%2:assert c<=2**(r//2)+r//2+1
    else:assert c<=({2:3,4:5}.get(r,2**(r//2)))
    return r,p,q,c
def families(n,a=0,F=()):
    if F:yield F
    for j in range(a,1<<n):
        tick()
        if all(i&j not in (i,j) for i in F):
            yield from families(n,j+1,F+(j,))
best=defaultdict(int)
for n in range(1,5):
    count=0
    for F in families(n):
        r,p,q,c=inspect(n,F);count+=1
        best[r]=max(c,best[r])
    print(n,count,cost)
print('max',sorted(best.items()))
for k in range(1,5):
    C=(1<<k)-1
    F=[C]+[(C^(1<<i))|(1<<(k+i)) for i in range(k)]
    data=inspect(2*k,F)
    assert data==(2*k+1,k+1,k,2**k+k+1)
    print(k,data,cost)
