from fractions import Fraction as F
from math import sqrt
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def rows(t,s,v):
    charge(1)
    m=2**(4-t)
    f=(s*s-t)//2
    g=v if t==4 else 0
    yield (m*t,m*f*f,m*f*g,m*g*g)
    if t<4:
        left=list(rows(t+1,s-1,-v))
        right=list(rows(t+1,s+1,v))
        charge(4*len(left)*len(right))
        for a in left:
            for b in right:
                yield tuple(x+y for x,y in zip(a,b))

def nonnegative(u,v):
    # sign of u+v sqrt(2)
    if u>=0 and v>=0:return True
    if u<0 and v<0:return False
    return u*u>=2*v*v if u>=0 else u*u<=2*v*v

trees=list(rows(0,0,1))
assert len(trees)==677
cert=[]
best=0
charge(15*len(trees))
for t,a,b,c in trees:
    if not t:continue
    # multiplier y=2−2√2, dual value 9/2−2√2
    u=9*t-2*a-8*b-24*c
    v=-4*t+8*b+16*c
    assert nonnegative(u,v)
    if not (u or v):cert.append((t,a,b,c))
    v0=F(a,t)-(F(b*b,c*t) if c else 0)
    best=max(best,v0)
print('active',sorted(cert))
print('deterministic information',best,'relative product',F(3,2)/best)
assert nonnegative(9-2*best,-4)
print('randomized information',4.5-2*sqrt(2),'relative product',1.5/(4.5-2*sqrt(2)))
print('charged incl replay',2*used)
