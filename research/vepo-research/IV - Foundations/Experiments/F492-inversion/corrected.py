from fractions import Fraction as F
from itertools import product
from math import prod
used=0
def charge(n):
    global used
    assert used+n<=749900
    used+=n

def multiply(row,signs):
    charge(len(row))
    nxt=[0]*(len(row)+1)
    for i,c in enumerate(row):
        nxt[i]-=c*signs[i]
        nxt[i+1]+=2*c*signs[i]
    return nxt

def check(path):
    h=len(path)
    x=F(2,5)
    likelihood=[F(1)]
    for s in path:
        likelihood.append(likelihood[-1]*(1+x*s)/2)
    row=[1]
    for j in range(1,h+1):
        row=multiply(row,path)
        charge(3*len(row))
        assert sum(abs(v) for v in row)<=3**j
        assert sum(p*c for p,c in zip(likelihood,row))==x**j
        score=0
        variance=0
        for i,p in enumerate(likelihood[:j+1]):
            score+=row[i]
            variance+=score**2*(p-(likelihood[i+1] if i<j else 0))
        assert variance>=x**(2*j)
    return max(abs(sum(row[:i+1])) for i in range(h+1))

for h in range(1,10):
    scores=[check(p) for p in product((-1,1),repeat=h)]
    print(h,min(scores),max(scores),3**h)

def compare(k,h):
    d=k
    g=[F(0),F(1,4*d)]+[F(i,d) for i in range(1,d+1)]
    x=[u*u for u in g]
    charge(len(g)**2+4*(h+1)*len(g))
    w=[1/prod(u-v for v in x if u!=v) for u in x]
    mass=sum(abs(z) for z in w)/2
    tv=0
    for truth in (-1,1):
        v=[z/mass for z in w]
        for j in range(h):
            after=[a*(1+u*truth*(-1)**j)/2 for a,u in zip(v,x)]
            diff=sum(v)-sum(after)
            if j<k:assert diff==0
            tv+=abs(diff)/4
            v=after
        tv+=abs(sum(v))/4
    assert tv<=F(1,2**(2*(k//2)))
    print('labels',k,h,'TV',float(tv),'upper',float(F(1,2**(2*(k//2)))))
for k in (4,8,16):
    compare(k,2*k)
print('charged incl replay',2*used)
