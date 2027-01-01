from itertools import combinations,product,accumulate
from math import comb,gcd,prod
from fractions import Fraction as Q
used=0
def reserve(k):
    global used
    assert used+k<=2200000
    used+=k
def sym(b,s):
    best=Q(0)
    for roots in combinations(range(b+1),s-1):
        reserve(b+1)
        h=[(-1)**t*comb(b,t)*prod(t-i for i in roots) for t in range(b+1)]
        acc=list(accumulate(h,initial=0))
        best=max(best,Q(max(acc)-min(acc),sum(map(abs,h))))
    return best
def det(A):
    if not A:return 1
    return sum((-1)**j*r*det([a[:j]+a[j+1:] for a in A[1:]]) for j,r in enumerate(A[0]) if r)
def maxclosure(w,b):
    # Maximize sum w (upper-lower) as a maximum closure in dimension b+1.
    N=1<<b
    D=[{} for _ in range(2*N+2)]
    src,sink=2*N,2*N+1
    def add(i,j,c):
        D[i][j]=c
        D[j][i]=0
    score=sum(map(abs,w))
    for i,v in enumerate([-a for a in w]+w):
        if v>0:add(src,i,v)
        if v<0:add(i,sink,-v)
        for j in range(b+1):
            if not i>>j&1:add(i,i|1<<j,score+1)
    while True:
        reserve(1)
        parent={src:None}
        q=[src]
        for x in q:
            for y,c in D[x].items():
                if c and y not in parent:
                    parent[y]=x
                    q.append(y)
        if sink not in parent:return score
        u=sink;P=[]
        while u!=src:
            P.append((parent[u],u));u=parent[u]
        z=min(D[i][j] for i,j in P)
        score-=z
        for i,j in P:D[i][j]-=z;D[j][i]+=z
for b in (2,3,4):
    rows=[(1,)+x for x in product((0,1),repeat=b)]
    C=set()
    for subset in combinations(rows,b):
        reserve(1)
        a=[(-1)**j*det([z[:j]+z[j+1:] for z in subset]) for j in range(b+1)]
        g=gcd(*a)
        if g:C.add((a[0]//g,)+tuple(sorted(z//g for z in a[1:])))
    best=Q(0)
    for a in C:
        reserve(1<<b)
        w=[(-1)**(sum(x)-1)*sum(i*j for i,j in zip(a,x)) for x in rows]
        best=max(best,Q(maxclosure(w,b),sum(map(abs,w))))
    print(b,len(C),best,sym(b,2))
for b in range(3,14,2):
    d=b//2
    reserve(1<<b)
    vals={x:(-1)**x.bit_count() for x in range(1<<b)}
    for x in vals:
        for j in range(d):
            vals[x]*=(x>>(2*j)&1)-(x>>(2*j+1)&1)
    P=[x for x,a in vals.items() if a>0]
    assert len(P)==1<<d and all(x&y!=x for x in P for y in P if x!=y)
    print("trade",b,Q(1,2),sym(b,d+1))
print("units",used)

