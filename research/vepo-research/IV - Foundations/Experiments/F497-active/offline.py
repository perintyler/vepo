from fractions import Fraction as F
from math import comb,prod,isqrt
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def assess(h,J,r):
    assert isqrt(h)**2==h
    S=sorted(set(range(1,r+1))|set(range(2,J+1,2)))
    a=F(1,64)
    charge((h+1)*(len(S)+1))
    delta=[F(0)]+[a**i*prod(F(j-i,j+i) for j in S)/(1+i)**3 for i in range(1,h+1)]
    def row(t):
        charge(3*(t+1)**2)
        coefficients=[(-1)**i*comb(t,i) for i in range(t+1)]
        ans=[]
        for k in range(t+1):
            ans.append(sum(u*v for u,v in zip(delta,coefficients)))
            nxt=[1]
            for i in range(1,t+1):
                nxt.append(nxt[-1]+coefficients[i]+coefficients[i-1])
            coefficients=nxt
        return ans
    # Relative to fair signs, the signed contrast acts linearly.
    end=row(h)
    base=[F(isqrt(i-1)+1,8*isqrt(h)) for i in range(1,J+1)]
    pred=reveal=raw=F(0)
    for t in range(h+1):
        current=row(t)
        for k in range(t+1):
            charge(4*(h-t+1)+2*J)
            den=sum((1+v)**k*(1-v)**(t-k) for u in base for v in (u,-u))/(2*J)
            path=sum(comb(h-t,i)*end[k+i] for i in range(h-t+1))/2**(h-t)
            assert path==current[k]
            l1=sum(comb(h-t,i)*(abs(end[k+i])+abs(end[h-k-i]))
                   for i in range(h-t+1))/2**(h-t+1)
            assert l1>=(abs(current[k])+abs(current[t-k]))/2
            if t<h:
                # Signed numerator for next yes after averaging truth.
                change=sum(comb(h-t-1,i)*(end[k+1+i]+end[h-k-1-i])
                           for i in range(h-t))/2**(h-t)
                pred=max(pred,abs(change)/den)
                if t<J:assert change==0
            raw=max(raw,l1)
            reveal=max(reveal,l1/den)
    if J==h:assert not pred
    if r==h:assert not reveal
    print(h,J,r,float(pred),float(raw),float(reveal))
for args in ((16,8,2),(16,16,2),(16,16,16),(36,8,2),(36,8,6),(36,16,4)):
    assess(*args)
print('charged incl replay',2*used)
