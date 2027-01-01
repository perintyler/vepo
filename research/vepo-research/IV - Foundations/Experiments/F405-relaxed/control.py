from fractions import Fraction as F
from math import comb
units=0
def charge():
    global units
    assert units<100000
    units+=1
def g(q,x):
    charge()
    l,r=0,1
    while comb(q+r,q+1)*x<=1:l,r=r,2*r
    while l+1<r:
        m=(l+r)//2
        if comb(q+m,q+1)*x<=1:l=m
        else:r=m
    return (q+x*comb(q+r,q+1))/r
def inv(q,y):
    charge()
    k=(q+1)//y+1
    return (y*k-q)/comb(q+k,q+1)

from split_tests import _extend
L=757171407973747049855
for a,b in ((9,8),(8,9)):
    x=F(1,L)
    for q in (b,a):
        x=g(q,x)
        print(q,x)
    print('normalized',float(x))
    for t in (1,2,100):
        v=_extend(a,L*t,_extend(b,L*t,t,10**50),10**50)
        print(t,v)
        assert abs(v-x*(L*t))<500
# x below 1/binom(2002,3) gives x^(1/6) < 31/1000.
assert F(31,1000)**6>F(1,comb(2002,3))
# g2(x) coefficients
assert F(1651,1000)**3>F(27,6)>F(1650,1000)**3
assert F(1650,1000)**6*2>F(1851,1000)**6
# T>=1900 error <= (5+6/1900)/1900 / 6^(1/3) < .002
assert F(1819,1000)**2>2*F(1653,1000)
assert F(1819,1000)+F(55,100)*F(1653,1000)*F(31,1000)<F(1851,1000)
print('guards ok',units)
