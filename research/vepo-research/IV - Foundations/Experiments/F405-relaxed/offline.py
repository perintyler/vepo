from fractions import Fraction as F
from math import comb
units=0
def charge():
    global units
    assert units<750000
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
def check(a,b,m):
    worst=F(0)
    arg=None
    strict=ties=0
    for t in range(1,m+1):
        u=F(1,comb(b+t,b+1))
        for x in (F(1,comb(a+t,a+1)),inv(a,u)):
            l=g(a,g(b,x))
            r=g(b,g(a,x))
            if l-r<worst:worst,arg=l-r,x
            strict+=int(l>r)
            ties+=int(l==r)
    if arg or (a,b)==(2,1):print(a,b,m,strict,ties,arg,worst)
for a in range(2,17):
    for b in range(1,a):check(a,b,2000 if a==2 else 200)
print('with replay',2*units)
