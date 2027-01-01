from math import comb,pi,sqrt,fsum
from fractions import Fraction as Q
small=[(m,r,d) for m in range(1,8) for r in range(4) for d in (1,2,5,7)]
large=[16,32,64,128,256,512]
units=10000+sum((2*m+r+1)*(m+1)*(m+4) for m,r,d in small)+sum((m+2)*(m+1)//2+30*m for m in large)
assert 279870+2*units<=1500000,units
def ratio(m,d,s,r=1):
    return Q(2*(m-s)*(d+s),(s+1)*(2*m+r-s))
def weights(m,r,d):
    n=2*m+r+d
    return [Q(comb(r+d,r)*comb(m,s)*2**s*d,comb(n,2*m+r-s)*(d+s)) for s in range(m+1)]
def two(m,r,d,b):
    k=2*m+r
    n=k+d
    p=Q()
    for a in range(m+1):
        for s in range(m-a+1):
            i=b-s-2*a
            if not 0<=i<=r or k-b<s:continue
            p+=Q(comb(m,a)*comb(m-a,s)*2**s*comb(d+r,i),comb(n,b))*Q(comb(k-b-s,2*(m-a-s)),comb(n-b-s,2*(m-a-s)))
    return p
for m,r,d in small:
    k=2*m+r
    p=weights(m,r,d)
    assert all(p[s+1]/p[s]==ratio(m,d,s,r) for s in range(m))
    for b in range(k+1):
        a=sum(x*Q(comb(b,s),comb(k-s,s)) for s,x in enumerate(p) if b<=k-s)
        assert a==two(m,r,d,b)
    assert sum(p)==sum((-1)**j*comb(m,j)*Q(comb(r+d,r+1),comb(r+d+2*j,r+1)) for j in range(m+1))
print("exact histories",len(small))
x=sqrt(3)-1
constant=(2-x)/x/sqrt(2*pi*(2-sqrt(3)))
print("predicted",round(2-x,6),round(constant,6))
for m in large:
    k=2*m+1
    mode=round(m*x)
    w=[1.]*(m+1)
    for s in range(mode,m):w[s+1]=w[s]*float(ratio(m,m,s))
    for s in reversed(range(mode)):w[s]=w[s+1]/float(ratio(m,m,s))
    norm=fsum(w)
    vals=[0.]*(m+1)
    for s,p in enumerate(w):
        for j in range(s,m+1):
            vals[j]+=p
            p*=1-s/(k-j)
    best=max(vals)
    print(m,round((k-vals.index(best))/m,6),round(sqrt(m)*best/norm,6),round(sqrt(m)*vals[mode]/norm,6))
    p=weights(m,1,m**3)
    assert p[-1]/sum(p)>=1-Q(m+1,2*m*m)
    print("dilute",round(float(p[-1]/sum(p)),6))
print("units",units)
