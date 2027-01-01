from fractions import Fraction as Q
from math import comb,sqrt,exp,pi,lgamma,log
from functools import cache
cases=(2,4,8,16,24,32)
units=50000+241*801+sum(3*(2*a+r)*(a+1)*(r+1) for m in cases for a in range(1,m+1) for r in (0,1))
assert units<=800000,units
@cache
def sequential(m,d,r):
    if m==0:return Q(1)
    n=2*m+d+r
    p=Q(2*m,n)*sequential(m-1,d,r)
    return p if not r else p+Q(d+r,n)*sequential(m,d,r-1)
@cache
def best(m,d,r,t):
    n=2*m+d+r
    if not m:return Q(1),0
    if t==1:return Q(comb(n-d,2*m),comb(n,2*m)),n-d
    def take(b):
        total=Q()
        for i in range(min(b,r)+1):
            for u in range(m+1):
                singles=b-i-2*u
                if not 0<=singles<=m-u:continue
                ways=comb(d+r,i)*comb(m,u)*comb(m-u,singles)*2**singles
                total+=ways*best(m-u-singles,d,r-i,t-1)[0]
        return total/comb(n,b)
    return max((take(b),b) for b in range(1,n-d+1))
for m in cases:
    d=m+2
    q=sequential(m,d,1)
    vals=[best(m,d,1,t) for t in range(1,5)]
    assert sorted(v for v,b in vals)==[v for v,b in vals] and vals[-1][0]<=q
    print(m,[(round(float(v/q),6),b) for v,b in vals])
def peak(x):
    k=int(x)
    return exp(-x+k*log(x)-lgamma(k+1)) if k else exp(-x)
for c in (1,2,3):
    vals=[]
    for t in (16,64,256,1024):
        d=t*t
        m=c*t
        p=[1.]
        for k in range(1,m+1):
            p.append(p[-1]*(m-k+1)*(m+1+k)/(2*k*(d+m-k)))
        vals.append(round(max(p)/sum(p),6))
    print("poisson",c,vals,round(peak(c*c/2),6))
sd=sqrt(2-sqrt(3))
def approx(y):
    # integrate over standardized normal below cutoff, midpoint in distance
    return sum(0.01*exp(-0.5*(y-0.01*(j+0.5))**2)/sqrt(2*pi)*
               peak((sd*0.01*(j+0.5))**2/6) for j in range(801))
print("grid",max((round(approx(j/60),7),round(j/60,6)) for j in range(241)))
print("units",units)
