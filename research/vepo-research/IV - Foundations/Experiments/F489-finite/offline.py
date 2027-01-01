from fractions import Fraction as F
from math import comb,prod
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def pmf(m,x):
    p=(1+x)/2
    charge(m+1)
    return [comb(m,i)*p**i*(1-p)**(m-i) for i in range(m+1)]

def collide(m,k,a,N,label):
    d=k if label else k//2
    g=[F(0),F(1,4*d)]+[F(i,d) for i in range(1,d+1)]
    t=[u**2 for u in g]
    charge(len(g)**2+len(g)*(m+1))
    w=[1/prod(u-v for v in t if v!=u) for u in t]
    mass=sum(abs(z) for z in w)/2
    x=[a*u for u in (t if label else g)]
    paths=[pmf(m,u) for u in x]
    delta=[sum(c*p for c,p in zip(w,row))/mass for row in zip(*paths)]
    if not label:
        delta=[(r+s)/2 for r,s in zip(delta,reversed(delta))]
    tv=sum(abs(v) for v in delta)/2
    H=int(4/x[1]**2)+1
    assert N*tv<F(1,10) and H*x[1]**2>=4
    print('labels',label,'m',m,'k',k,'scale',a,'N',N,'N TV',float(N*tv),'H',H)
    if m==k:assert not tv
    else:assert tv>0

# Validate the block-product mean and variance recurrence by direct enumeration.
def validate(x,r,k,a):
    q=pmf(r,x)
    vals=[F(2*i-r,r)/a for i in range(r+1)]
    e=x/a
    v=(x*x+(1-x*x)/r)/a**2
    from itertools import product
    charge((r+1)**k*k)
    for j in range(1,k+1):
        total=second=0
        for ids in product(range(r+1),repeat=j):
            prob=prod(q[i] for i in ids)
            val=prod(vals[i] for i in ids)
            total+=prob*val
            second+=prob*val**2
        assert total==e**j and second==v**j

for label in (True,False):
    collide(8,8,F(1),1000,label)
    collide(64,6,F(1,8),1000,label)
    collide(128,10,F(1,16),100000,label)
for x in (F(0),F(1,8),F(1,2),F(1)):
    validate(x,5,4,F(1,4))
print('charged incl replay',used*2)
