from itertools import product
from fractions import Fraction as F
def charge(c):
    # (chain,side,central)
    return {v for v in product(range(3),repeat=2)
            if v[c[0]]==c[1] or (c[2] and v[c[0]]==2)}
units=8**2*9+sum((3*b)**3*2 for b in range(3,14))
assert units<=750000
for c,d in product(product(range(2),repeat=3),repeat=2):
    if c[:2]!=d[:2]:
        assert len(charge(d)-charge(c))>=2-c[2]
    if c[:2]==d[:2] and c[2]<d[2]:
        assert len(charge(d)-charge(c))==3
for b in range(3,14):
    n=3*b-1
    for a in range(n+1):
        for p in range(n-a+1):
            for z in range(n-a-p+1):
                c=n-a-p-z
                # a,p private, z double purchases, c central.
                for x,y in ((a,p),(p,a)):
                    intact=(x+c)//b + y//b
                    assert intact<=2 and n-z-b*intact>=b-1-z
                assert 3*(a+p+2*z)+a+p+4*c==4*n+2*z
    lower=F(4*n,3)+F(2*(b-1),9)
    upper=4*b-1+(b-1)//2
    print(b,lower,upper)
    assert lower<=upper
print("units",units)
