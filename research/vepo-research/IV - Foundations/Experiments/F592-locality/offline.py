from fractions import Fraction as F
from math import prod,comb

cases=((5,5),(12,12),(32,24),(64,30),(128,44))
units=sum((n+1)*(d+1)*(d+12) for n,d in cases)+100000
assert units<=750000,units
for n,degree in cases:
    q=[F(j==0) for j in range(n+1)]
    low=-1
    high=None
    for d in range(degree+1):
        a=[comb(i,d)*comb(n+d-i,d) for i in range(n+d+1)]
        for _ in range(d):a=[v-u for u,v in zip(a,a[1:])]
        norm=comb(2*d,d)*comb(n+d+1,2*d+1)
        assert a[0]==comb(n,d) and sum(x*x for x in a)==norm
        q=[v-F(a[0]*x,norm) for v,x in zip(q,a)]
        z=prod(F(n-i,n+1+i) for i in range(d+1))
        assert q[0]==sum(x*x for x in q)==z
        if not z:continue
        mass=sum(x for x in q if x>0)
        if F(5,2)*q[0]/mass>=F(2,n+1):low=d
        if z<=F(1,n*n) and high is None:high=d
    # Reconstruct the signed matched laws at the last separating degree.
    q=[F(j==0) for j in range(n+1)]
    for d in range(low+1):
        a=[comb(i,d)*comb(n+d-i,d) for i in range(n+d+1)]
        for _ in range(d):a=[v-u for u,v in zip(a,a[1:])]
        norm=sum(x*x for x in a)
        q=[v-F(a[0]*x,norm) for v,x in zip(q,a)]
    mass=sum(x for x in q if x>0)
    assert q[0]>0 and sum(q)==0
    assert all(sum(v*comb(j,r) for j,v in enumerate(q))==0 for r in range(low+1))
    assert F(5,2)*q[0]/mass>=F(2,n+1)
    print(n,low,high,float(q[0]/mass))
print("units",units)
