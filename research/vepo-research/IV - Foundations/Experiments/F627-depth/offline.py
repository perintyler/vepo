from fractions import Fraction as Q
from math import comb
from functools import cache
from collections import Counter
grid=[(h,m,z,r) for h in (2,3,4) for m in range(1,9) for z in range(1,5) for r in range(z)]
units=30000+sum((m+3)*(h*m+r)*(m+1)*(r+1)+100 for h,m,z,r in grid)
units+=sum((d+1)*(h*d+1)*(d+1) for h in (2,3,4) for d in range(9))
assert units<=800000,units
def C(n,k):return comb(n,k) if 0<=k<=n else 0
@cache
def covered(h,d,v):
    return sum((-1)**j*comb(d,j)*C(h*(d-j),v) for j in range(d+1))
@cache
def sequential(h,m,z,r):
    if m==0:return Q(1)
    p=Q(h*m,h*m+z)*sequential(h,m-1,z,r)
    if r:p+=Q(z,h*m+z)*sequential(h,m,z-1,r-1)
    return p
def choices(h,m,z,r,t):
    for b in range(1,h*m+r+1):
        p=Q(0)
        for s in range(min(b,r)+1):
            for d in range(min(b-s,m)+1):
                v=b-s
                if v>h*d:continue
                p+=comb(z,s)*comb(m,d)*covered(h,d,v)*value(h,m-d,z-s,r-s,t-1)
        yield p/comb(h*m+z,b)
@cache
def value(h,m,z,r,t):
    if not m:return Q(1)
    if t==1:return Q(comb(h*m+r,h*m),comb(h*m+z,h*m))
    return max(choices(h,m,z,r,t))
counts=Counter()
fail=[]
for h,m,z,r in grid:
    a=m
    depth=1
    while a:
        a-= (a+h-1)//h
        depth+=1
    opt=sequential(h,m,z,r)
    assert value(h,m,z,r,depth)==opt>value(h,m,z,r,depth-1)
    counts[h,m,depth]+=1
    x=list(choices(h,m,z,r,2))
    if x[m+r-1]<max(x):
        fail.append((h,m,z,r,m+r,x[m+r-1],1+x.index(max(x)),max(x)))
print("cases",len(grid),"units",units)
print("depths",sorted(counts))
print("suboptimal batch",len(fail),fail[:4])
