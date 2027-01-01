from fractions import Fraction as Q
from math import asin,pi
units=sum(n-1 for n in range(2,65))*7*20
assert units==282240 and units<=500000
for n in range(2,65):
    for k in range(2,n+1):
        for d in (1,2,4,8,16,64,256):
            eta=Q(1,d)
            t=min(1,Q(k,n)+eta*Q(n-1,n))
            a=Q(k-1,n-1)
            b=-Q(1-t,n-1)
            assert abs(a-b-t)<=eta
            # equicorrelation local PSD extrema from uniform k-subsets
            assert 1+(k-1)*a*(n-1)/(k-1)==k
            assert 1-t+(k-1)*b*(n-1)/(k-1)==0
            # dual
            assert t==min(1,Q(k,n)+eta*Q(n-1,n))
            p=2*asin(float(a)/8)/pi
            q=2*asin(float(b+t)/8)/pi
            assert abs(p-q)<=float(eta)/8+1e-14
            assert d*d*(p-q)**2/(1-q*q)<.02
            if n==16 and k==4:
                print(d*d,t,round(p,6),round(q,6))
print("units",units)
