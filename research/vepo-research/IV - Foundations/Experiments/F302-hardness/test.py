from fractions import Fraction as F
from math import prod
from itertools import product
from random import Random
rng=Random(302)
used=0
def charge(n):
    global used
    assert used+n<=1200000
    used+=n
def test(items):
    n=len(items)
    m=n+24
    W=sum(items)
    step=F(1,16*W**2)
    pad=F(9,10)
    P=pad**24
    s=[1-step*a for a in items]+[pad]*24
    c=[(v*v-v/2)/(2-v) for v in s]
    C=prod(c)
    assert all(F(1,4)<u<F(1,2) for u in c)
    # Check exact local upper bound even with the extra probe.
    assert max(C/u for u in c)<4*C
    charge(25*2**n+len(items))
    sums=set()
    pts=set()
    for bits in product((0,1),repeat=n):
        total=sum(w for w,b in zip(items,bits) if b)
        sums.add(total)
        x=prod(v for v,b in zip(s,bits) if b)
        assert 0<=x-(1-step*total)<step/8
        for j in range(25):pts.add(pad**j*x)
    targets=range(W+1) if W<40 else sorted({0,W,W//2,items[0],max(0,W-1)})
    charge(len(targets)*(len(pts)+2*m+4))
    for B in targets:
        x=P*(1-step*B)
        lamb=C/(2*x)
        delta=P*step/4
        ordinary=C*x/(8*(2*m+1))
        cut=lamb+C*x/2-lamb*delta**2
        assert 0<ordinary<lamb<1
        assert max(4*C,C+ordinary,lamb+ordinary*(2*m+1))<cut
        assert all(1-(1-lamb)*(1-ordinary)**(t-1)<cut for t in range(2,2*m+2))
        best=max(C*y+lamb*(1-y*y) for y in pts)
        assert (best>=cut)==(B in sums)
    print(n,W,len(pts),len(targets),used,flush=True)
for z in [[1],[1,2,4],[2,2,3,7],[1,3,5,7,9],[3,11,13,29,41,72],[101,201,301,401,501,601,701],[2**40+3,2**32-1,3,1]]:
    test(z)
