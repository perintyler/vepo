from math import prod, comb
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def error(x,H):
    if x==1:return F(0)
    if x==0:return F(1,2)
    p=(1+x)/2
    a,b=p.numerator,p.denominator-p.numerator
    term=b**H
    value=0
    charge((H+1)//2)
    for j in range((H+1)//2):
        value+=term
        term=term*(H-j)*a//((j+1)*b)
    return F(value,(a+b)**H)

def witness(m,label):
    d=m if label else m//2
    grid=[F(0),F(1,4*d)]+[F(i,d) for i in range(1,d+1)]
    t=[u*u for u in grid]
    x=t if label else grid
    charge(len(x)**2)
    w=[1/prod(a-b for b in t if a!=b) for a in t]
    w=[a/w[0] for a in w]
    mass=sum(max(0,a) for a in w)
    left=[max(a,0)/mass for a in w]
    right=[max(-a,0)/mass for a in w]
    def mean(weights,fn):
        charge(len(x))
        return sum(v*fn(u) for v,u in zip(weights,x))
    for j in range(d+1):
        assert sum(a*u**j for a,u in zip(w,t))==0
    for h in range(m+1):
        def likelihood(u):
            p=(1+u)/2
            z=p**h*(1-p)**(m-h)
            return z if label else (z+p**(m-h)*(1-p)**h)/2
        assert mean(left,likelihood)==mean(right,likelihood)
    if label:
        assert mean(left,lambda u:error(u,1))==mean(right,lambda u:error(u,1))
    else:
        assert mean(left,lambda u:u)!=mean(right,lambda u:u)
    H=int(4/x[1]**2)+1
    a=mean(left,lambda u:error(u,H))
    b=mean(right,lambda u:error(u,H))
    print(label,m,H,round(float(left[0]),6),round(float(a),6),round(float(b),6))
    assert a-b>F(1,4)
    if m==2:
        print(x,left,right)

for m in (1,2):witness(m,True)
for m in (2,4,8,16):witness(m,False)
print('charged incl replay',used*2)
