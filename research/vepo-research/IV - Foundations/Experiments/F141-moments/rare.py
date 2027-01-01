from fractions import Fraction as F
from math import comb
bill=0
for b in [4,6,8,10,12,14,16,18,20,24,32,48]:
    bill+=2500
    assert bill<=40000
    r=F(1,2**(b//2))
    u=r*r
    h=[(1-r)**3+3*r*(1-r)**2,3*r*r*(1-r),0,r**3]
    assert sum(h)==1
    for m in (2,3):
        g=h if m==3 else [1-u,u]
        hist=[sum(x*y for i,x in enumerate(h) for j,y in enumerate(g) if i+j==k)
              for k in range(2*m+1)]
        A=sum(x*F(k,2*m)**b for k,x in enumerate(hist))
        ref=sum(comb(m,k)*u**k*(1-u)**(m-k)*F(k,m)**b for k in range(m+1))
        copies=2048
        finite=sum(x*F(comb(k*copies,b),comb(2*m*copies,b)) for k,x in enumerate(hist))
        assert finite<=A
        if b>=32:
            assert finite>ref
        print(b,m,float(A/ref),float(finite/ref))
print('charged',bill)
