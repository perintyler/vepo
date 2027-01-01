from math import comb
from fractions import Fraction as F
b=120
bad=sum(comb(b,i) for i in range(b+1) if not 3*b<=8*i<=5*b)
print("bad union",float(F(7*bad,2**b)))
assert 56*bad<=2**b
units=0
for a in range(3*b//8,5*b//8+1):
    for c in range(3*b//8,5*b//8+1):
        for n11 in range(max(0,a+c-b),min(a,c)+1):
            units+=1
            n00=b+n11-a-c
            if 3*(n00+n11)>=b:assert 24*min(n00,n11)>=b
for labels in range(3**7):
    units+=1
    assert max(sum((labels//3**i)%3==j for i in range(7)) for j in range(3))>=3
delta=F(8,35*24**4)
assert (b//24)**3*F(1,24)/(35*b**3)==delta/8
for k in (7,10,50,840,2000):
    # L=1 normalization, upper on adaptive, lower on static
    w=F(3,5)
    baseline=3*w
    lower,d=min((baseline+i*w+min(F(3),F(8,2**i)),i) for i in range(k+1))
    upper=baseline+3*w+1-delta+8*delta/16
    units+=k+1
    assert d==3 and lower-upper==delta/2
print('delta',delta,'gap/L',lower-upper,'units',units)
