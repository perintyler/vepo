from fractions import Fraction as F
from math import prod
for k in range(7):
    m=10**k
    o=(m,m,F(1,m))
    b=prod(1+x for x in o)
    p=(1+sum(o))/b
    mult=prod(1+x*(1+x)/b for x in o)
    ratio=p*p*b/mult
    assert ratio>1
    print(m,p,ratio,float((ratio-1)/p**2))
