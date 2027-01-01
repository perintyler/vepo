from math import comb, exp
from fractions import Fraction as Q
from anonymous import target_loads

used=58847
def charge(k):
    global used
    if used+k>200000: raise RuntimeError("cap")
    used+=k


def evaluate(h,r,p):
    charge(65)
    (x,y),c=target_loads(r,2,p)
    m=round(c*h)
    t=round(x*h)
    last=m-t
    total=Q()
    # Probability exactly u unseen, then conditional chance of missing zero
    # members of an independent uniform r-set by factorial moments.
    norm=0
    for u in range(h+1):
        charge(h-u+1)
        ways=comb(h,u)*sum((-1)**j*comb(h-u,j)*(h-u-j)**t for j in range(h-u+1))
        norm+=ways
        if not ways: continue
        if not u:
            total+=ways
            continue
        charge(min(u,r)+1)
        success=sum(Q((-1)**j*comb(r,j)*comb(u,j)*(u-j)**last,comb(h,j)*u**last)
                    for j in range(min(u,r)+1))
        assert 0<=success<=1
        total+=ways*success
    assert norm==h**t
    print(h,r,p,t,last,round(float(total/norm),6))


for h in [8,32,64,128]:
    for r in [h//2,h]:
        for p in [.5,.9]:
            evaluate(h,r,p)
print("aggregate",used)
