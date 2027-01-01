from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from math import log
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n
getcontext().prec=60
def solve(m,r):
    charge(161*r+(r+1)**2)
    a,b=D(0),D(m*m)
    for _ in range(150):
        t=(a+b)/2
        v=[D(1)]
        for _ in range(r):v.append((v[-1]+(v[-1]**2+4*t).sqrt())/2)
        if v[-1]>m:b=t
        else:a=t
    scale=1<<90
    S=[F(m)]+[F(int(x*scale),scale) for x in v[-2::-1]]
    Y=[x*(x-y) for x,y in zip(S,S[1:])]
    assert min(Y)>0 and max(Y)-min(Y)<F(1,10**18)
    cuts=sorted({F(0),F(1)}|{(-x)%1 for x in S})
    V=[F(0)]*r
    for p,q in zip(cuts,cuts[1:]):
        A=[int(x+(p+q)/2) for x in S]
        assert A[0]==m and A[-1]==1 and A==sorted(A,reverse=True)
        for j,(x,y) in enumerate(zip(A,A[1:])):V[j]+=(q-p)*x*(x-y)
    assert min(Y)<=max(V)<=max(Y)+F(1,4)
    if r==2:
        g=[(m-j)*(m-j-1) for j in range(m)]
        l=max(j for j,v in enumerate(g) if v>=j*m)
        exact=l*m+F(m*(g[l]-l*m),m+g[l]-g[l+1])
        assert min(Y)<=exact<=max(V)
    return max(V)-min(Y)
cases=[]
for m in range(2,33):
    for r in (1,2,3,4,6,9,16,24):
        cases.append((solve(m,r),m,r))
d,m,r=max(cases)
print('rounding',len(cases),float(d),m,r)
charge(65536)
x=D(0)
for j in range(1,65537):
    x=(x+(x*x+4).sqrt())/2
    if j in (4,16,256,4096,65536):
        print(j,round(float(j/(x*x)),8),round(float(2*j-x*x)-log(j)/2,8))
print('units with replay',2*units)
