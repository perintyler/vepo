from fractions import Fraction as F
from math import comb,pi,sqrt
from itertools import combinations
used=0
def charge(n):
    global used
    if used+n>165000:raise RuntimeError(used,n)
    used+=n

def candidates(h,r):
    for k in range(max(0,r-2*h),r//3+1):
        lo,hi=max(3*k,r-h+k),(r+3*k)//2
        if lo<=hi:
            yield lo,k
            if hi>lo:yield hi,k

def solve(points,q):
    heights={}
    for x,y in points:
        heights[x]=min(y,heights.get(x,y))
    hull=[]
    for x,y in sorted(heights.items()):
        while len(hull)>=2:
            (a,b),(c,d)=hull[-2:]
            if (d-b)*(x-c)<(y-d)*(c-a):break
            hull.pop()
        hull.append((x,y))
    for a,b in hull:
        if a==q:return F(b)
    for (a,b),(c,d) in zip(hull,hull[1:]):
        if a<q<c:return b+(q-a)*(d-b)/(c-a)
    raise AssertionError

def brute(h,r,q):
    allpts=set()
    charge((h+1)**2)
    for k in range(h+1):
        for pairs in range(h-k+1):
            singles=r-3*k-2*pairs
            if 0<=singles<=h-k-pairs:allpts.add((3*k+pairs,k))
    charge(len(allpts)**2)
    return min([F(y) for x,y in allpts if x==q]+
        [y+(q-x)*(v-y)/(u-x) for (x,y) in allpts for (u,v) in allpts if x<q<u])

for h in (*range(2,11),16,32,64,128):
    H=3*h
    cost=0
    for r in range(H+1):
        charge(4+2*(r//3-max(0,r-2*h)+1))
        q=F(r*(r-1),H-1)
        y=solve(candidates(h,r),q)
        if h<=8: assert y==brute(h,r,q)
        assert max(0,(2*q-r)/3)<=y<=max(0,(2*q-r)/3)+3
        assert y<=F(h*comb(r,3),comb(H,3))
        cost+=F(comb(H,r),2**H)*(r-q+y)
    print(h,round(float(cost/h),7),round(float(cost-F(3*h,4))/sqrt(H),7),used)
    if h==2:assert cost==F(7*h,8)
    else:assert cost<F(7*h,8)
for n in range(10,610,2):
    charge(10)
    m=n//2
    N=n-1
    for b in (0,1):
        r=m-b
        u=F(comb(r,3),comb(N,3))
        assert F(3*b,N)+3*u*F(7,6)<=F(m,N)
print('limit',1/(6*sqrt(2*pi)),'charged',used)
