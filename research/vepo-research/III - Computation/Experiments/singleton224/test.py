import sys,itertools
from fractions import Fraction as Q
print(sys.version)
ops=0
for k in range(1,1025):
    full=Q(k//2+1,k+1)
    assert full>=Q(1,2) and full-(Q(1,k+2) if k%2==0 else 0)<=Q(1,2)
    ops+=1
for k in range(1,8):
    # target T=0, owner a=1, external witnesses 1..k. b=k+1 other owner or 2.
    alln=paid=corr=0
    for P in itertools.permutations(range(k+2)):
        ops+=1
        x=P.index(0)
        t=sum(P.index(i)<x for i in range(1,k+1))
        a=P.index(1)
        b=P.index(k+1)
        paid+= t%2==0 and x<max(a,b)
        if k>=2:corr+= t%2==0 and x<max(a,P.index(2))
        alln+=1
    print(k,paid,corr,alln)
    assert 2*paid<=alln and 2*corr<=alln
for k in range(8):
    # singleton D=0, ordinary target T=k+1. T may itself be a witness after D.
    saved=alln=0
    for P in itertools.permutations(range(k+2)):
        ops+=1
        x=P.index(k+1)
        d=P.index(0)
        saved+=d<x and d%2==0
        alln+=1
    assert 4*saved>=alln
    print('third',k,saved,alln)
print(ops)
assert ops<3000000
