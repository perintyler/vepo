from fractions import Fraction as F
from itertools import product
units=0
def charge(k):
    global units
    assert units+k<=375000
    units+=k
def run(n,h):
    M=64
    R=4*M*M
    L=[F(1,R**i) for i in range(h)]
    tau=L[-1]**2/(4*n*M*M)
    keys=list(product(range(h),repeat=n-1))
    def encode(key):
        g=[-j for j in key]+[-sum(sum(L[j:-1]) for j in key)/F(2*M)]
        scale=[L[j] for j in key]+[F(1)]
        original=[[F((a+2*i+sum(key))%n,n-1) for i in range(n)] for a in range(n)]
        out=[[(h+n+v+tau*x/y)/(2*(h+n)) for v,x,y in zip(g,row,scale)] for row in original]
        return scale,original,out
    blocks=[encode(k) for k in keys]
    allrows=[u for _,_,out in blocks for u in out]
    assert all(0<=x<=1 for u in allrows for x in u)
    def dot(x,y):return sum(i*j for i,j in zip(x,y))
    def value(ch,p,u,check=None):
        total=0
        for c in zip(*ch):
            charge(len(u)*n)
            w=[v*z for v,z in zip(c,p)]
            best,j=max((dot(w,row),j) for j,row in enumerate(u))
            if check!=None:assert j//n==check
            total+=best
        return total
    A=[[F(1+int(i==j)*n,2*n) for j in range(n)] for i in range(n)]
    S=[[F(1)] for _ in range(n)]
    extreme=[[int(i==j) for j in range(n)] for i in range(n)]
    failed=0
    for k,(scale,u,_) in enumerate(blocks):
        for weights in (list(range(1,n+1)),[1]*n):
            p=[F(x,sum(weights)) for x in weights]
            Z=dot(p,scale)
            q=[x*y/Z for x,y in zip(p,scale)]
            for ch in (A,S,extreme):
                delta=value(ch,q,allrows,k if ch!=extreme else None)-value(S,q,allrows,k)
                want=(value(ch,p,u)-value(S,p,u))*tau/(2*(h+n)*Z)
                if ch==extreme:failed+=int(delta!=want)
                else:assert delta==want
    assert failed>0
    print(n,h,len(keys),max(x.denominator.bit_length() for row in allrows for x in row),failed)
for args in ((3,2),(3,3),(4,2)):run(*args)
print('including replay',2*units)
