from functools import cache
from fractions import Fraction as F
from math import comb
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
@cache
def opt(n,b,q):
    # n untouched ternaries and b unresolved pairs of weights (3,3)
    charge(3)
    a=8**n*3**b
    if n and q:a=max(a,8*opt(n-1,b,q-1)+opt(n-1,b+1,q-1))
    if b and q:a=max(a,6*opt(n,b-1,q-1))
    return a
@cache
def adaptive(n,q):
    charge(1)
    if not q:return 8**n
    if q==1:return 11*8**(n-1)
    return 8*adaptive(n-1,q-1)+6*adaptive(n-1,q-2)
for n in range(4,257,4):
    charge(n+1)
    k=3*n//4
    bound=12**n
    fixed=sum(comb(k,j)*8**(n-j)*6**j for j in range(n-k+1))
    adaptive_score=adaptive(n,n)
    assert 0<fixed<=bound
    assert F(adaptive_score,bound)==F(15,16)+F(1,16)*F(-1,3)**n
    if n<=20:
        exact=opt(n,0,n)
        assert max(fixed,adaptive_score)<=exact<=bound
    if n in (4,8,16,20,32,64,128,256):
        print(n,'ratios',round(fixed/bound,6),round(adaptive_score/bound,6),
              round(exact/bound,6) if n<=20 else '-')
print('units with replay',2*units)
